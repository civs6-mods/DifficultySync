"""Use the local game's own schemas and XML. All SQL runs in memory."""
from pathlib import Path
import sqlite3
import sys
import re
from collections import Counter
import xml.etree.ElementTree as ET
import zipfile
from build import LANGUAGES, VERSION, MOD, ROOT, GROUPS, LEVELS, ITEMS, PREFIX, catalogue

base = Path(sys.argv[1]) / 'Base' / 'Assets'
manifest = ET.parse(MOD/'DifficultySync.modinfo')
tags = {r.get('Tag') for r in ET.parse(MOD/'Text.xml').findall('.//Row') if r.get('Language') == 'zh_Hans_CN'}
with zipfile.ZipFile(ROOT/'dist'/f'DifficultySync-{VERSION}.zip') as archive:
    for f in manifest.findall('Files/File'):
        assert archive.read('DifficultySync/'+f.text) == (MOD/f.text).read_bytes()
    assert len(archive.namelist()) == 1 + len(manifest.findall('Files/File'))

def translations():
    source = (base/'Text/LocalizationDatabase_Data.sql').read_text(encoding='utf-8-sig')
    langs = set(re.findall(r"""INSERT INTO "Languages" VALUES\('([^']+)'""", source))
    assert set(LANGUAGES) == langs
    tables = {lang: {} for lang in langs}
    for r in ET.parse(MOD/'Text.xml').findall('.//Row'):
        lang, tag, value = r.get('Language'), r.get('Tag'), r.findtext('Text')
        assert tag not in tables[lang] and value and value.strip()
        assert not re.search(r'[{}]|LOC_DSYNC_', value), (lang, tag)
        if not lang.startswith(('zh_', 'ja_')):
            assert not re.search(r'[一-鿿]', value), (lang, tag)
        tables[lang][tag] = value
    for field, key in [('Name','title'),('Description','description')]:
        ref = manifest.findtext('Properties/'+field)
        text = manifest.find(f"LocalizedText/Text[@id='{ref}']")
        assert {x.tag: x.text for x in text} == {l: t[key] for l,t in LANGUAGES.items()}
    def markers(s):
        return Counter(re.findall(r'\[.*?\]|[+-]?[0-9]+%?', s))
    for lang, table in tables.items():
        assert set(table) == tags
        assert table['LOC_DSYNC_SECTION_NAME'] == LANGUAGES[lang]['title']
        for tag, text in table.items():
            assert markers(text) == markers(tables['zh_Hans_CN'][tag]), (lang,tag,text)
    print('Localization OK',len(langs),'languages,',len(tags),'labels and tips each')


def db():
    conn = sqlite3.connect(':memory:')
    conn.row_factory = sqlite3.Row
    return conn

def frontend(hd):
    c = db()
    c.executescript((base/'Configuration/Data/Schema/SetupParameters.sql').read_text(encoding='utf-8-sig'))
    if hd:
        c.execute("""INSERT INTO Parameters (ParameterId,Name,Domain,ConfigurationGroup,ConfigurationId,GroupId)
                     VALUES ('GameMode_Military','test','bool','Game','GAMEMODE_MILITARY','GameModes')""")
    c.executescript((MOD/'Setup.sql').read_text(encoding='utf8'))
    for n, level in enumerate(LEVELS,1):
        qid = PREFIX+level
        q = c.execute('SELECT SQL FROM Queries WHERE QueryId=?',(qid,)).fetchone()[0]
        gates = dict(c.execute('SELECT ConfigurationId,ConfigurationValue FROM ParameterQueryDependencies WHERE ParameterQueryId=?',(qid,)))
        assert gates['GAME_HANDICAP']=='DIFFICULTY_'+level and gates['RULESET']=='RULESET_EXPANSION_2'
        rows = list(c.execute(q))
        assert len(rows) == len(set(p['ParameterId'] for p in rows))
        checks = set()
        for p in rows:
            assert p['SupportsSinglePlayer'] and not any(p['Supports'+k] for k in ('LANMultiplayer','InternetMultiplayer','HotSeat','PlayByCloud'))
            assert p['Name'] in tags and p['Description'] in tags
            if p['Domain']=='bool':
                checks.add(p['ParameterId'][len(PREFIX):])
                dep = dict(c.execute('SELECT ConfigurationId,ConfigurationValue FROM ParameterDependencies WHERE ParameterId=?',(p['ParameterId'],)))
                assert sorted(dep.values()) == ['DS_CUSTOM','DS_PICK']
                assert p['DefaultValue']==0
            else:
                options = list(c.execute('SELECT * FROM DomainValues WHERE Domain=?',(p['Domain'],)))
                assert p['DefaultValue'] in {v['Value'] for v in options}
                assert all(v['Name'] in tags and v['Description'] in tags for v in options)
        assert checks==set(catalogue(n,hd))
        if n==5: assert len(checks)==(20 if hd else 12)
    print('Front end OK', 'HD' if hd else 'GS', len(LEVELS), 'difficulty levels')

def actions(config):
    rules = {r.get('id'):r for r in manifest.findall('ActionCriteria/Criteria')}
    for a in sorted(manifest.findall('InGameActions/UpdateDatabase'), key=lambda a:int(a.findtext('Properties/LoadOrder'))):
        rule = rules[a.get('criteria')]
        assert rule.findtext('RuleSetInUse')=='RULESET_EXPANSION_2'
        if all(config.get(v.findtext('ConfigurationId')) == v.findtext('Value') for v in rule.findall('ConfigurationValueMatches')):
            yield (MOD/a.findtext('File')).read_text(encoding='utf8')

def gameplay():
    c=db()
    data=base/'Gameplay/Data'
    schema=(data/'Schema/01_GameplaySchema.sql').read_text(encoding='utf-8-sig')
    for table in ('MajorStartingUnits','RequirementSets','RequirementSetRequirements','Modifiers','TraitModifiers'):
        start=schema.index('CREATE TABLE "'+table+'"')
        c.executescript(schema[start:schema.index(';',start)+1])
    for name, tables in [('Eras',['MajorStartingUnits']),('Leaders',['RequirementSets','RequirementSetRequirements','Modifiers','TraitModifiers'])]:
        root=ET.parse(data/(name+'.xml'))
        for table in tables:
            for row in root.findall(table+'/Row'):
                values={**row.attrib, **{k.tag:k.text for k in row}}
                if 'DIFFICULTY' not in str(values) and 'BARBARIAN_CAMP_GOLD_SCALING' not in str(values): continue
                fields=','.join('"' + k + '"' for k in values)
                c.execute(f"INSERT INTO {table} ({fields}) VALUES ({','.join('?' for _ in values)})",
                          [{'true':1,'false':0}.get(str(v).lower(),v) for v in values.values()])
    assert c.execute("SELECT count(*) FROM MajorStartingUnits WHERE AiOnly=1").fetchone()[0]>=24
    world='\n'.join(c.iterdump())
    tests=[({'MODE':'DS_OFF','PRODUCTION':'1','YIELDS':'DS_PICK'},set()),
           ({'MODE':'DS_ALL'},set(ITEMS)),({'MODE':'DS_START'},set(GROUPS['UNITS'][1]))]
    for group,(_,keys) in GROUPS.items():
        tests.append(({'MODE':'DS_CUSTOM',group:'DS_GROUP'},set(keys)))
        for key in keys:
            tests.append(({'MODE':'DS_CUSTOM',group:'DS_PICK',key:'1'}, {key}))
    tests.append((dict(MODE='DS_CUSTOM',UNITS='DS_PICK',SETTLER='1',BUILDER='1',YIELDS='DS_GROUP',BATTLE='DS_PICK',EXPERIENCE='1'),
                  set(GROUPS['YIELDS'][1]) | {'SETTLER','BUILDER','EXPERIENCE'}))
    for config, expected in tests:
        d=db()
        d.executescript(world)
        steps=list(actions({PREFIX+k:v for k,v in config.items()}))
        for step in steps[:-1]: d.executescript(step)
        assert {r[0] for r in d.execute('select Choice from DS_Choices')} == expected
        d.executescript(steps[-1])
        for row in d.execute('SELECT * FROM MajorStartingUnits WHERE MinDifficulty IS NOT NULL'):
            key={'UNIT_SETTLER':'SETTLER','UNIT_BUILDER':'BUILDER'}.get(row['Unit'],'TROOPS')
            assert row['AiOnly']==int(key not in expected)
        for key in GROUPS['YIELDS'][1]+['STRENGTH','EXPERIENCE']:
            token={'STRENGTH':'COMBAT','EXPERIENCE':'UNIT_XP'}.get(key,key)
            gate=d.execute('SELECT OwnerRequirementSetId FROM Modifiers WHERE ModifierId=?',('HIGH_DIFFICULTY_'+token+'_SCALING',)).fetchone()[0]
            requirements={r[0] for r in d.execute('SELECT RequirementId FROM RequirementSetRequirements WHERE RequirementSetId=?',(gate,))}
            assert 'REQUIRES_HIGH_DIFFICULTY' in requirements
            assert ('REQUIRES_PLAYER_IS_AI' in requirements)==(key not in expected)
        assert bool(d.execute("SELECT * FROM TraitModifiers WHERE ModifierId='BARBARIAN_CAMP_GOLD_SCALING'").fetchone())==('CAMPS' not in expected)
    print('Gameplay selection and base data OK',len(tests),'cases')

translations()
frontend(False)
frontend(True)
gameplay()
