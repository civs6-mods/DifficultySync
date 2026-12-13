"""Generate native setup parameters and matching mod actions from one catalogue."""
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parent
MOD = ROOT / 'src' / 'DifficultySync'
GUID = 'cb7a42be-bf5c-445b-85f6-b3f234625f0e'
LEVELS = ('PRINCE', 'KING', 'EMPEROR', 'IMMORTAL', 'DEITY')
GROUPS = {
    'UNITS': ('开局单位', 'SETTLER BUILDER TROOPS SCOUT'),
    'YIELDS': ('城市产出', 'PRODUCTION GOLD SCIENCE CULTURE FAITH'),
    'BATTLE': ('战斗加成', 'STRENGTH EXPERIENCE'),
    'RELIEF': ('减免惩罚', 'CAMPS LOYALTY UPKEEP'),
    'HD': ('和而不同', 'HOUSING AMENITIES PEOPLE RESOURCES EMBARK THEME'),
}
GROUPS = {key: (name, members.split()) for key, (name, members) in GROUPS.items()}
ITEMS = [key for _, members in GROUPS.values() for key in members]
PREFIX = 'DSYNC_'


def catalogue(n, hd):
    """Estimates in setup are explanatory. Apply.sql always uses the loaded rules."""
    result = {}
    def option(key, name, tip):
        result[key] = name, tip

    if n >= 3:
        qty = 1 if hd or n < 5 else 2
        option('SETTLER', f'开拓者  +{qty}', '建城时陆续获得额外开拓者。基础开拓者照常保留。')
    if n >= 2:
        option('BUILDER', f'建造者  +{n // 2}', '建城后获得额外建造者，出现时间与 AI 一致。')
        name = '军事单位  随时代变化' if hd else f'军事单位  +{n-1}'
        option('TROOPS', name, '远古开局为勇士，后续时代按对应兵种发放。'
               + ('和而不同会改变前两个时代的数量与发放时间，侦察兵单独选择。' if hd else ''))
    if hd and n >= 3:
        option('SCOUT', '侦察兵  +2（远古、古典）', '和而不同在远古和古典开局提供额外侦察兵，其他时代无此奖励。')

    for key, name, base, first, step in [
        ('PRODUCTION', '生产力', 20, 12, 5), ('GOLD', '金币', 20, 5, 2),
        ('SCIENCE', '科技值', 8, 12, 5), ('CULTURE', '文化值', 8, 12, 5),
        ('FAITH', '信仰值', 8, 2, 2)
    ]:
        amount = n * (first if hd else base)
        suffix = f'，每时代 +{step*n}%' if hd else ''
        option(key, f'[ICON_{key}] {name}  +{amount}%{suffix}',
               f'同步 AI 的城市{name}加成。' + ('前项为远古加成，后项随文明进入新时代叠加。' if hd else '对所有城市生效。'))
    if n >= 2:
        option('STRENGTH', f'战斗力  +{n-1}', '让玩家单位获得与当前难度 AI 相同的战斗力修正。')
    option('EXPERIENCE', f'战斗经验  +{n*10}%', '同步单位获得战斗经验的加成。单位初始等级不变。')
    if n >= 2:
        option('CAMPS', '清剿营地  免扣金币', '取消仅针对玩家的高难度清剿奖励扣减。基础金额仍随速度及其他规则变化。')
    if n >= 3:
        option('LOYALTY', '占领城市  免除戒严惩罚', '取消皇帝及以上仅针对玩家的戒严修正（-3）。其他忠诚度规则照常生效。')
    if hd:
        if n >= 3:
            for key, name in [('HOUSING', '住房'), ('AMENITIES', '宜居度')]:
                option(key, f'每城{name}  +{1 + int(n==5)}', f'同步和而不同为高难度 AI 城市提供的额外{name}。')
        option('PEOPLE', '区域与建筑  额外伟人点', '共享和而不同指定区域与建筑的伟人点加成，保留原有例外。')
        if n == 5:
            option('UPKEEP', '城市维护  免除额外费用', '移除和而不同的玩家专属高难度城市维护费。正常维护费不受影响。')
            option('RESOURCES', '已发现的战略资源  +2', '获得和而不同的神级 AI 战略资源补贴，仍需解锁相应资源。')
            option('EMBARK', '开拓者与建造者提前下水', '同步和而不同对开拓者与建造者的上船许可。')
            option('THEME', '巨作自动主题化', '同步和而不同为神级 AI 提供的建筑与奇观主题化效果。')
    return result


def quote(v):
    if type(v) in (int, float):
        return str(v)
    return "'" + v.replace("'", "''") + "'"


def insert(table, columns, rows):
    return ('INSERT INTO ' + table + ' (' + columns + ') VALUES\n' +
            ',\n'.join('  (' + ', '.join(map(quote, row)) + ')' for row in rows) + ';\n')


def setup():
    # A dedicated parameter query per difficulty allows the engine to refresh
    # labels without replacing AdvancedSetup.lua or losing the checkbox IDs.
    values, params, deps, queries, gates = [], [], [], [], []
    strings = ET.Element('GameData')
    texts = ET.SubElement(strings, 'LocalizedText')
    for language in ('zh_Hans_CN', 'en_US'):
        row = ET.SubElement(texts, 'Row', Tag='LOC_DSYNC_SECTION_NAME', Language=language)
        ET.SubElement(row, 'Text').text = '共享 AI 加成'
    tags = {}
    def loc(s):
        if s not in tags:
            tag = f'LOC_DSYNC_{len(tags):03}'
            tags[s] = tag
            for language in ('zh_Hans_CN', 'en_US'):
                row = ET.SubElement(texts, 'Row', Tag=tag, Language=language)
                ET.SubElement(row, 'Text').text = s
        return tags[s]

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
            items = catalogue(n, hd)
            def param(key, name, tip, kind, default, pos):
                params.append(('DSync', profile, PREFIX+key, loc(name), loc(tip), kind, default,
                               'Game', PREFIX+key, 'GameOptions', 0, 0, 0, 0, pos))

            mode = 'DS_MODE_' + profile
            modes = [('DS_OFF', '关闭', '保持本局原有规则。AI 的难度待遇始终不变。')]
            if 'TROOPS' in items:
                modes.append(('DS_START', '只同步开局', '玩家获得与 AI 相同的额外开局单位。产出、战斗和其他规则保持原样。'))
            modes.extend([('DS_ALL', '全部同步', '玩家获得下列各组全部适用的待遇。AI 保留原有加成。[NEWLINE]' +
                           '、'.join(name for name, keys in GROUPS.values() if any(k in items for k in keys))),
                          ('DS_CUSTOM', '自定义', '在下方按组同步，或选“逐项选择”只勾需要的项目。更换方案会清除收起的选择。')])
            domain(mode, modes)
            param('MODE', '同步方案', '只为玩家补齐难度待遇。', mode, 'DS_OFF', 1)
            for i, (group, (name, keys)) in enumerate(GROUPS.items(), 2):
                available = [key for key in keys if key in items]
                if not available:
                    continue
                kind = 'DS_' + profile + '_' + group
                summary = '[NEWLINE]'.join(items[k][0] for k in available)
                domain(kind, [('DS_NONE', '不同步', '保留本组原有规则。[NEWLINE]' + summary),
                              ('DS_GROUP', '全组同步', '同步以下项目。[NEWLINE]' + summary),
                              ('DS_PICK', '逐项选择', '仅同步下方勾选的项目。换回其他选项时清空勾选。')])
                param(group, name, summary, kind, 'DS_NONE', i)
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
    (MOD/'Setup.sql').write_text(sql, encoding='utf8')
    write_xml(strings, 'Text.xml')


def write_xml(root, file):
    ET.indent(root, space='  ')
    ET.ElementTree(root).write(MOD/file, encoding='utf-8', xml_declaration=True)


def manifest():
    add = ET.SubElement
    root = ET.Element('Mod', id=GUID, version='1')
    props = add(root, 'Properties')
    for key, val in dict(Name='共享 AI 加成', Authors='xuanda0201',
                         Description='在创建游戏的高级设置中，让玩家按需获得 AI 加成。适用于风云变幻单人新局，王子及以上。',
                         CompatibleVersions='2.0', AffectsSavedGames='1', SupportsSinglePlayer='1',
                         SupportsMultiplayer='0', SupportsHotSeat='0').items():
        add(props, key).text = val
    add(add(root,'Dependencies'), 'Mod', id='4873eb62-8ccc-4574-b784-dda455e74e68', title='Gathering Storm')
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
    with zipfile.ZipFile(ROOT/'dist'/'DifficultySync-0.1.0.zip','w',zipfile.ZIP_DEFLATED) as archive:
        for f in files:
            archive.write(MOD/f, 'DifficultySync/'+f)
    print(f'Packaged {len(files)} files')
