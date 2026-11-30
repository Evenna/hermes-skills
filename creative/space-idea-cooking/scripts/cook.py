#!/usr/bin/env python3
"""SPACE·COOK 两段式烹饪测试器（纯 stdlib）。
用法:
  DEEPSEEK_API_KEY=... python3 cook.py IE-178 SC-115 CH-136 HT-178 [--corpus /root/space-corpus] [--show]
  也可用 --env /path/.env 读取 DEEPSEEK_API_KEY。--show 打印 Call1 中间结果。
"""
import json, os, re, sys, urllib.request, pathlib

HERE = pathlib.Path(__file__).resolve().parent.parent
REF = (HERE / 'references' / 'output-format.md').read_text(encoding='utf-8')

def block(title):
    m = re.search(r'### ' + re.escape(title) + r'.*?```\n(.*?)```', REF, re.S)
    return m.group(1)

def split(p):
    s, u = p.split('USER:\n', 1)
    return s.replace('SYSTEM:\n', '', 1).strip(), u.strip()

def load_cards(corpus, ids):
    allc = {}
    for k in ['ie', 'ht', 'sc', 'ch']:
        f = pathlib.Path(corpus) / f'{k}.json'
        if f.exists():
            for x in json.load(open(f, encoding='utf-8')):
                allc[x['id']] = x
    pairs = {}
    t = pathlib.Path(corpus) / 'tensions.txt'
    if t.exists():
        for line in t.read_text(encoding='utf-8').splitlines():
            p = line.split('|')
            if len(p) == 3: pairs[p[0]] = p[1:]
    out = []
    for i in ids:
        x = allc.get(i)
        if not x: sys.exit(f'找不到卡 {i}')
        if i.startswith('IE'): out.append(f"【未来信号】{i} {x['name']}：{x['desc']}")
        elif i.startswith('HT'): out.append(f"【可借鉴机制】{i} {x['name']}：{x['desc']}")
        elif i.startswith('SC'): out.append(f"【人群与情境】{i} {x['name']}：{x['who']}，{x['moment']}。心里想：{x.get('emo','')}")
        else:
            a, b = pairs.get(i, [x['name'], x['block']])
            out.append(f"【需求与挑战】{i} {x['name']}：想「{a}」又「{b}」。限制：{x['block']}。（语料作者的方向，可反驳：{x.get('twist','')}）")
    return '\n'.join(out)

BASE = os.environ.get('COOK_BASE_URL', 'https://api.deepseek.com')
MODEL = os.environ.get('COOK_MODEL', 'deepseek-chat')

def chat(key, system, user, temp):
    body = json.dumps({'model': MODEL, 'temperature': temp,
                       'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}]}).encode()
    req = urllib.request.Request(BASE.rstrip('/') + '/chat/completions', body,
                                 {'Content-Type': 'application/json', 'Authorization': 'Bearer ' + key})
    r = json.load(urllib.request.urlopen(req, timeout=540))
    t = r['choices'][0]['message']['content'].strip()
    t = re.sub(r'^```(json)?', '', t).rstrip('`').strip()
    return json.loads(t[t.find('{'):t.rfind('}') + 1])

SCHEMA = re.search(r'## 2\. 后端 JSON.*?```json\n(.*?)```', REF, re.S).group(1)

import random
from collections import Counter

def pot_state(ids, rng=None):
    """锅况由代码判定（见 references/pot-state.md）。返回 (state, brief)。"""
    c = Counter(i[:2] for i in ids)
    n, k, m = len(ids), len(c), max(c.values())
    missing = [x for x in ['IE', 'SC', 'CH', 'HT'] if x not in c]
    miss = '、'.join({'IE': '未来信号', 'SC': '人群与情境', 'CH': '需求与挑战', 'HT': '可借鉴机制'}[x] for x in missing)
    if n == 1:
        return 'single', '单料（只放了 1 张卡）：一料四吃，4 个方向尽量拉开，每个都写 kitchen_added。'
    if k <= 2 or n == 2:
        return 'thin', f'清汤（{n} 张卡，缺：{miss}）：缺的角色由厨房补上，写进 kitchen_added，用户选的卡当主角。3 稳 + 1 野。'
    if n >= 10 or m >= 4:
        return 'overflow', f'满锅（{n} 张卡，单类最多 {m} 张）：每个点子必须用上全部卡，尽全力做，不故意做差。先找冲突，再主次分层，只保留 1 个核心动作，诚实打 fit/strained，给出 suggest_keep。结果不保证完美。出 3 个点子。'
    if n >= 6 or m >= 3:
        return 'full', f'料多（{n} 张卡，单类最多 {m} 张）：每个点子必须用上全部卡，尽全力做。先找冲突，再主次分层，只保留 1 个核心动作，诚实打 fit/strained，给出 suggest_keep。3 稳 + 1 野。'
    return 'right', f'刚好（{n} 张卡，{k} 类' + (f'，缺：{miss}，由厨房补上' if missing else '') + '）：标准流程，3 稳 + 1 野。'

def main():
    a = sys.argv[1:]
    corpus = '/root/space-corpus'; env = None; show = '--show' in a
    if '--corpus' in a: corpus = a[a.index('--corpus') + 1]
    if '--env' in a: env = a[a.index('--env') + 1]
    ids = [x for x in a if re.match(r'^(IE|HT|SC|CH)-\d+$', x)]
    key = os.environ.get('COOK_API_KEY') or os.environ.get('DEEPSEEK_API_KEY')
    if not key and env:
        for line in open(env):
            if line.startswith('DEEPSEEK_API_KEY='): key = line.split('=', 1)[1].strip().strip('"\'')
    if not key: sys.exit('缺 DEEPSEEK_API_KEY')
    recipe = load_cards(corpus, ids)
    state, brief = pot_state(ids)
    print(f'# 锅况 {state}: {brief}', file=sys.stderr)
    s1, u1 = split(block('Call 1'))
    u1 = u1.replace('{recipeText}', recipe).replace('{potBrief}', brief)
    u1 = re.sub(r'\{remix \?.*?\}\n', '', u1)
    c1 = chat(key, s1, u1, 1.0)
    if show: print(json.dumps(c1, ensure_ascii=False, indent=1))
    s2, u2 = split(block('Call 2'))
    u2 = u2.replace('{recipeText}', recipe).replace('{potBrief}', brief).replace('{call1_json}', json.dumps(c1, ensure_ascii=False)).replace('{schema}', SCHEMA)
    c2 = chat(key, s2, u2, 0.7)
    c2.setdefault('pot', {}).update({'state': state})
    print(json.dumps(c2, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    main()
