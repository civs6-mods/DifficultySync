"""Generate native setup parameters and matching mod actions from one catalogue."""
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile
import json

ROOT = Path(__file__).resolve().parent
MOD = ROOT / 'src' / 'DifficultySync'
GUID = 'cb7a42be-bf5c-445b-85f6-b3f234625f0e'
LEVELS = ('PRINCE', 'KING', 'EMPEROR', 'IMMORTAL', 'DEITY')
VERSION = '0.1.2'
LANGUAGES = {p.stem: json.loads(p.read_text(encoding='utf8'))
             for p in sorted((ROOT/'locales').glob('*.json'))}
ZH = LANGUAGES['zh_Hans_CN']
GROUPS = {
    'UNITS': ('units', 'SETTLER BUILDER TROOPS SCOUT'),
    'YIELDS': ('yields', 'PRODUCTION GOLD SCIENCE CULTURE FAITH'),
    'BATTLE': ('battle', 'STRENGTH EXPERIENCE'),
    'RELIEF': ('relief', 'CAMPS LOYALTY UPKEEP'),
    'HD': ('hd', 'HOUSING AMENITIES PEOPLE RESOURCES EMBARK THEME'),
}
GROUPS = {key: (name, members.split()) for key, (name, members) in GROUPS.items()}
ITEMS = [key for _, members in GROUPS.values() for key in members]
PREFIX = 'DSYNC_'


def catalogue(n, hd, t=ZH):
    """Numbers describe the preview. Apply.sql uses actual loaded rules."""
    result = {}

    def option(key, amount=None, label=None, extra=''):
        k = key.lower()
        name = t[label or k]
        if amount is not None:
            name += f'  +{amount}'
        result[key] = name, t[k+'Help'] + extra

    if n >= 3:
        option('SETTLER', 1 if hd or n < 5 else 2)
    if n >= 2:
        option('BUILDER', n // 2)
        if hd:
            option('TROOPS', label='eraTroops', extra=t['hdTroopsHelp'])
        else:
            option('TROOPS', n-1)
    if hd and n >= 3:
        option('SCOUT')
    for key, base, first, step in [
        ('PRODUCTION', 20, 12, 5), ('GOLD', 20, 5, 2),
        ('SCIENCE', 8, 12, 5), ('CULTURE', 8, 12, 5), ('FAITH', 8, 2, 2)
    ]:
        name = t[key.lower()]
        amount = n * (first if hd else base)
        suffix = t['era'].format(value=step*n) if hd else ''
        label = f'[ICON_{key}] {name}  +{amount}%{suffix}'
        help_text = t['yieldHelp'].format(name=name) + t['eraHelp' if hd else 'baseHelp']
        result[key] = label, help_text
    if n >= 2:
        option('STRENGTH', n-1)
    option('EXPERIENCE', f'{n*10}%')
    if n >= 2:
        option('CAMPS')
    if n >= 3:
        option('LOYALTY')
    if hd:
        if n >= 3:
            for key in ('HOUSING', 'AMENITIES'):
                option(key, 1 + int(n==5))
        option('PEOPLE')
        if n == 5:
            for key in ('UPKEEP', 'RESOURCES', 'EMBARK', 'THEME'):
                option(key)
    return result


def quote(v):
    if type(v) in (int, float):
        return str(v)
    return "'" + v.replace("'", "''") + "'"


def insert(table, columns, rows):
    return ('INSERT INTO ' + table + ' (' + columns + ') VALUES\n' +
            ',\n'.join('  (' + ', '.join(map(quote, row)) + ')' for row in rows) + ';\n')


def setup():
    strings = ET.Element('GameData')
    texts = ET.SubElement(strings, 'LocalizedText')
    tags = []
    sql = setup_language('zh_Hans_CN', texts, tags)
    for language in LANGUAGES:
        if language != 'zh_Hans_CN' and setup_language(language, texts, tags) != sql:
            raise ValueError('Inconsistent parameter setup in ' + language)
    (MOD/'Setup.sql').write_text(sql, encoding='utf8')
    write_xml(strings, 'Text.xml')


def setup_language(language, texts, tags):
    # A dedicated parameter query per difficulty allows the engine to refresh
    # labels without replacing AdvancedSetup.lua or losing the checkbox IDs.
    values, params, deps, queries, gates = [], [], [], [], []
    # The first pass fixes the tag for each use. Translated labels may coincide.
    t = LANGUAGES[language]
    labels = {'LOC_DSYNC_SECTION_NAME': t['title']}
    source_tags = {}
    index = 0

    def loc(s):
        nonlocal index
        if language == 'zh_Hans_CN':
            tags.append(source_tags.setdefault(s, f'LOC_DSYNC_{len(source_tags):03}'))
        tag = tags[index]
        index += 1
        if labels.setdefault(tag, s) != s:
            raise ValueError(f'{language} has inconsistent translations for {tag}')
        return tag

    def domain(key, rows):
        for i, (value, name, tip) in enumerate(rows):
            values.append((key, value, loc(name), loc(tip), i+1))

    def dependency(key, parent, value):
        deps.append((PREFIX + key, 'Game', PREFIX + parent, 'Equals', value))

    for group, (_, children) in GROUPS.items():
        dependency(group, 'MODE', 'DS_CUSTOM')
        for child in children:
            dependency(child, 'MODE', 'DS_CUSTOM')
            dependency(child, group, 'DS_PICK')

    for n, level in enumerate(LEVELS, 1):
        qid = PREFIX + level
        queries.append((qid, f"SELECT * FROM Parameters WHERE Key1='DSync' AND Key2='{level}'"))
        gates.extend([(qid, 'Game', 'GAME_HANDICAP', 'Equals', 'DIFFICULTY_' + level),
                      (qid, 'Game', 'RULESET', 'Equals', 'RULESET_EXPANSION_2'),
                      (qid, 'Game', 'WORLD_BUILDER', 'NotEquals', 1)])
        for hd in (False, True):
            profile = ('HD_' if hd else 'GS_') + level
            items = catalogue(n, hd, t)
            def param(key, name, tip, kind, default, pos):
                params.append(('DSync', profile, PREFIX+key, loc(name), loc(tip), kind, default,
                               'Game', PREFIX+key, 'GameOptions', 0, 0, 0, 0, pos))

            mode = 'DS_MODE_' + profile
            modes = [('DS_OFF', t['off'], t['offHelp'])]
            if 'TROOPS' in items:
                modes.append(('DS_START', t['start'], t['startHelp']))
            groups = [t[name] for name, keys in GROUPS.values() if any(k in items for k in keys)]
            sep = '、' if language in ('zh_Hans_CN','zh_Hant_HK','ja_JP') else ', '
            modes.extend([('DS_ALL', t['all'], t['allHelp']+'[NEWLINE]'+sep.join(groups)),
                          ('DS_CUSTOM', t['custom'], t['customHelp'])])
            domain(mode, modes)
            param('MODE', t['mode'], t['modeHelp'], mode, 'DS_OFF', 1)
            for i, (group, (name, keys)) in enumerate(GROUPS.items(), 2):
                available = [key for key in keys if key in items]
                if not available:
                    continue
                kind = 'DS_' + profile + '_' + group
                summary = '[NEWLINE]'.join(items[k][0] for k in available)
                domain(kind, [('DS_NONE', t['none'], t['noneHelp']+'[NEWLINE]'+summary),
                              ('DS_GROUP', t['group'], t['groupHelp']+'[NEWLINE]'+summary),
                              ('DS_PICK', t['pick'], t['pickHelp'])])
                param(group, t[name], summary, kind, 'DS_NONE', i)
                for j, key in enumerate(keys, 1):
                    if key in items:
                        param(key, *items[key], 'bool', 0, i + j/10)

    sql = '-- Generated by build.py. Native single-player setup, no UI file replacement.\n'
    sql += insert('DomainValues', 'Domain,Value,Name,Description,SortIndex', values)
    sql += insert('Parameters', 'Key1,Key2,ParameterId,Name,Description,Domain,DefaultValue,ConfigurationGroup,ConfigurationId,GroupId,SupportsLANMultiplayer,SupportsInternetMultiplayer,SupportsHotSeat,SupportsPlayByCloud,SortIndex', params)
    sql += """-- Fallback position at the end of the primary stack for nonstandard setup screens.
DELETE FROM Parameters WHERE Key1='DSync' AND substr(Key2,1,3) <>
  CASE WHEN EXISTS (SELECT 1 FROM Parameters WHERE ParameterId='GameMode_Military' AND ConfigurationId='GAMEMODE_MILITARY')
  THEN 'HD_' ELSE 'GS_' END;
UPDATE Parameters SET Key2=substr(Key2,4), SortIndex=SortIndex + 99000
WHERE Key1='DSync';
"""
    sql += insert('ParameterDependencies', 'ParameterId,ConfigurationGroup,ConfigurationId,Operator,ConfigurationValue', deps)
    sql += insert('Queries', 'QueryId,SQL', queries)
    sql += insert('ParameterQueries', 'ParameterQueryId,QueryId', [(q,q) for q,_ in queries])
    sql += insert('ParameterQueryDependencies', 'ParameterQueryId,ConfigurationGroup,ConfigurationId,Operator,ConfigurationValue', gates)
    for tag, text in labels.items():
        row = ET.SubElement(texts, 'Row', Tag=tag, Language=language)
        ET.SubElement(row, 'Text').text = text
    return sql


def write_xml(root, file):
    ET.indent(root, space='  ')
    ET.ElementTree(root).write(MOD/file, encoding='utf-8', xml_declaration=True)


def manifest():
    add = ET.SubElement
    root = ET.Element('Mod', id=GUID, version='3')
    props = add(root, 'Properties')
    for key, val in dict(Name='LOC_DSYNC_MOD_NAME', Authors='xuanda0201',
                         Description='LOC_DSYNC_MOD_DESCRIPTION',
                         CompatibleVersions='2.0', AffectsSavedGames='1', SupportsSinglePlayer='1',
                         SupportsMultiplayer='0', SupportsHotSeat='0').items():
        add(props, key).text = val
    add(add(root,'Dependencies'), 'Mod', id='4873eb62-8ccc-4574-b784-dda455e74e68', title='Gathering Storm')
    localized = add(root, 'LocalizedText')
    for key, field in [('NAME','title'), ('DESCRIPTION','description')]:
        text = add(localized, 'Text', id='LOC_DSYNC_MOD_'+key)
        for lang, t in LANGUAGES.items():
            add(text, lang).text = t[field]
    criteria, front, game = (add(root, k) for k in ('ActionCriteria','FrontEndActions','InGameActions'))
    files = set()
    def action(key, file, order, match=None, kind='UpdateDatabase'):
        attrs = {'id': PREFIX+key}
        if match is not None:
            attrs['criteria'] = PREFIX+key
            c = add(criteria,'Criteria',id=PREFIX+key)
            add(c,'RuleSetInUse').text='RULESET_EXPANSION_2'
            for k,v in match.items():
                rule = add(c,'ConfigurationValueMatches')
                for tag, value in [('Group','Game'),('ConfigurationId',PREFIX+k),('Value',v)]:
                    add(rule,tag).text=value
        a = add(front if match is None else game, kind, **attrs)
        # Read the loaded config and gameplay rules after other mods.
        add(add(a,'Properties'),'LoadOrder').text=str(9500000+order)
        add(a,'File').text=file
        files.add(file)
    action('SETUP','Setup.sql',0)
    action('TEXT','Text.xml',0,kind='UpdateText')
    ui = add(front,'ImportFiles',id='DSYNC_SECTION')
    for file in ('ToolTipLoader_DSync.lua', 'DSyncSection.xml', 'DSyncSection.lua'):
        add(ui,'File').text=file
        files.add(file)
    (MOD/'Init.sql').write_text('CREATE TABLE DS_Choices (Choice TEXT PRIMARY KEY);\n',encoding='utf8')
    action('INIT','Init.sql',0,{})
    def select(key, keys, **match):
        file = 'Choices/'+key+'.sql'
        (MOD/file).write_text(insert('DS_Choices','Choice',[(k,) for k in keys]),encoding='utf8')
        action(key,file,1,match)
    select('ALL',ITEMS,MODE='DS_ALL')
    select('START',GROUPS['UNITS'][1],MODE='DS_START')
    for group, (_,keys) in GROUPS.items():
        select(group,keys,MODE='DS_CUSTOM',**{group:'DS_GROUP'})
        for key in keys:
            select(key,[key],MODE='DS_CUSTOM',**{group:'DS_PICK',key:'1'})
    action('APPLY','Apply.sql',2,{})
    listing = add(root,'Files')
    for f in sorted(files):
        add(listing,'File').text=f
    write_xml(root,'DifficultySync.modinfo')
    return sorted(files | {'DifficultySync.modinfo'})


if __name__ == '__main__':
    (MOD/'Choices').mkdir(exist_ok=True)
    (ROOT/'dist').mkdir(exist_ok=True)
    setup()
    files = manifest()
    with zipfile.ZipFile(ROOT/'dist'/f'DifficultySync-{VERSION}.zip','w',zipfile.ZIP_DEFLATED) as archive:
        for f in files:
            archive.write(MOD/f, 'DifficultySync/'+f)
    print(f'Packaged {len(files)} files')
