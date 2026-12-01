"""Builds garden/preciso-me-encontrar/ (index.html and tab.txt) from this folder.

    python3 scripts/tabs/preciso-me-encontrar/build.py

Inputs:
- source.txt: the hand-checked tab blocks (only the 6-line e|…E| blocks are read, in order);
- this file: edits to those blocks, generated blocks, chord rows (CH), EN/PT captions (CAP), SECTIONS;
- page.tmpl: the page's HTML, CSS and JS, including SHAPES and I18N (not .html, so Pages won't serve it).
Output: index.html with SECTIONS inlined and the English song, intro and credits pre-rendered for
crawlers and no-JS readers, plus the plain-text tab.txt.
Never edit the generated files by hand; change this folder and re-run."""
import html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', '..', 'garden', 'preciso-me-encontrar')
src = os.path.join(HERE, 'source.txt')
L = open(src).read().split('\n')
raw = []
i = 0
while i < len(L):
    if L[i].startswith('e|'):
        raw.append(L[i:i + 6]); i += 6
    else:
        i += 1
assert len(raw) == 20, len(raw)
KEYS = [1, 2, 3, 4, 4.5] + list(range(5, 20))
B = {k: list(raw[n]) for n, k in enumerate(KEYS)}

def gen(notes, width):
    rows = {s: ['-'] * width for s in 'eBGDAE'}
    for c, s, f in notes:
        for k, ch in enumerate(str(f)):
            assert rows[s][c + k] == '-', (c, s, f)
            rows[s][c + k] = ch
    return [f'{s}|' + ''.join(rows[s])[2:] + '|' for s in 'eBGDAE']

def setc(block, string, col, ch, expect):
    r = 'eBGDAE'.index(string); line = block[r]
    assert line[col] == expect, (string, col, line[col])
    block[r] = line[:col] + ch + line[col + 1:]

# Intro A line 2: the audio goes Bb straight to G (no open A).
setc(B[2], 'A', 37, '-', '0')

# Chorus 2: after Gm/F the bass rises G, A, Bb into C7 (performance; the lesson adds a B).
B['c2rise'] = gen([(3,'A',1),(3,'D',0),(5,'G',3),(7,'B',3), (11,'A',0),(11,'D',0),(13,'G',3),(15,'B',3),
                   (19,'E',3),(19,'D',0),(21,'G',3),(23,'B',3), (27,'E',2),(27,'D',0),(29,'G',3),(31,'B',3),
                   (35,'E',1),(35,'D',0),(37,'G',3),(39,'B',3), (43,'E',3),(47,'A',0),(51,'A',1),
                   (55,'A',3),(57,'D',2),(57,'G',3),(57,'B',1)], 64)

# Verse 2: block G#° instead of the arpeggio, A7/C# before the run (block 12 without its final Dm).
v2a = [l for l in B[12]]
for s, col, f in (('e', 65, '1'), ('B', 63, '3'), ('G', 61, '2'), ('D', 61, '0')):
    setc(v2a, s, col, '-', f)
B['v2a'] = v2a
# Verse 2 line 2, shortened: F A D C B Bb, then A G.
B['v2b'] = gen([(3,'E',1),(5,'G',2),(7,'B',3), (11,'A',0),(13,'G',2),(15,'B',3),(15,'e',1),
                (19,'D',0),(21,'G',2),(23,'B',3),(25,'e',1), (29,'A',3),(31,'G',2),(33,'B',3),(35,'e',1),
                (39,'A',2), (43,'A',1),(43,'D',2),(45,'G',0),(47,'B',3),(49,'e',0),
                (53,'A',0), (57,'E',3),(59,'D',2),(59,'G',3),(59,'B',3)], 66)

# Final verse: verse 1 bass (D C# C B Bb), then on the first pass the D C Bb A walk into Gm6.
B['fin1'] = gen([(3,'D',0),(5,'G',2),(7,'B',3),(9,'e',1), (11,'A',4), (15,'A',3),(17,'G',2),(19,'B',3),(21,'e',1),
                 (25,'A',2), (29,'A',1),(29,'D',2),(31,'G',0),(33,'B',3),(35,'e',0),
                 (39,'D',0),(43,'A',3),(47,'A',1),(51,'A',0), (55,'E',3),(57,'D',2),(57,'G',3),(57,'B',3)], 64)
# Final baixaria: ... D F E C# Bb A G F E, then D.
B['fin2'] = gen([(3,'G',1),(5,'G',2),(7,'G',0),(9,'D',3),(11,'D',2),(13,'D',0),(15,'A',4),(17,'A',1),(19,'A',0),
                 (21,'E',4),(25,'A',2),(27,'D',0),(29,'D',3),(31,'D',2),(33,'A',4),(35,'A',1),(37,'A',0),
                 (39,'E',3),(41,'E',1),(43,'E',0),(47,'D',0),(49,'G',2),(51,'B',3),(53,'e',1)], 60)

CH = {
 1: [(3,'Dm'),(11,'Dm/C'),(21,'Gm6/Bb'),(41,'A7(b13)'),(49,'A7')],
 2: [(3,'Dm'),(11,'Dm/C'),(19,'Gm6/Bb'),(43,'Gm6')],
 3: [(19,'G#°'),(37,'A7'),(47,'A7/G')],
 4: [(3,'Dm'),(11,'Dm/C'),(19,'Dm/B'),(27,'Gm6/Bb'),(35,'A7'),(43,'A7/C#'),(51,'Dm')],
 4.5: [(3,'Dm'),(11,'Dm/C'),(19,'Gm6/Bb'),(27,'Gm6'),(35,'G#°'),(43,'A7'),(51,'A7/C#'),(59,'Dm')],
 5: [(28,'Eb°'),(50,'D7'),(58,'D7/C')],
 6: [(3,'Gm/Bb'),(11,'Gm/A'),(19,'Gm'),(27,'Gm/F#'),(35,'Gm/F'),(43,'Gm'),(51,'Gm/F'),(59,'C7/E')],
 7: [(3,'C7/E'),(11,'C7/G'),(19,'C7'),(27,'C7/G'),(35,'F'),(45,'Gm6/Bb'),(55,'A7'),(63,'Dm')],
 8: [(3,'Dm'),(13,'Dm/C'),(25,'Gm6/Bb'),(45,'Gm6')],
 9: [(19,'G#°'),(49,'A7')],
 10: [(3,'A7'),(49,'Dm/F')],
 11: [(3,'Dm/F'),(11,'Dm/A'),(19,'Dm'),(29,'Dm/C'),(43,'D'),(47,'C#'),(51,'C'),(55,'B'),(63,'Gm6/Bb'),(73,'Gm6')],
 12: [(19,'G#°'),(37,'A7'),(51,'A7/C#'),(61,'Dm')],
 13: [(3,'C7/E'),(13,'C'),(17,'B'),(21,'Bb'),(33,'C7/Bb'),(43,'C7'),(59,'F')],
 14: [(11,'D'),(15,'C#'),(19,'C'),(23,'B'),(31,'Gm6/Bb'),(39,'A7'),(47,'Dm')],
 16: [(3,'C7/G'),(13,'C'),(17,'B'),(21,'Bb'),(31,'C7/Bb'),(41,'C7'),(57,'F')],
 17: [(3,'F'),(11,'E'),(15,'Eb'),(19,'D'),(23,'C#'),(27,'C'),(31,'B'),(35,'Gm6/Bb'),(43,'A7'),(51,'Dm')],
 'c2rise': [(3,'Gm/Bb'),(11,'Gm/A'),(19,'Gm'),(27,'Gm/F#'),(35,'Gm/F'),(43,'G'),(47,'A'),(51,'Bb'),(55,'C7')],
 'v2a': [(19,'G#°'),(37,'A7'),(51,'A7/C#')],
 'v2b': [(3,'Dm/F'),(11,'Dm/A'),(19,'Dm'),(29,'Dm/C'),(39,'B'),(43,'Gm6/Bb'),(53,'A'),(57,'Gm6')],
 'fin1': [(3,'Dm'),(11,'C#'),(15,'Dm/C'),(25,'B'),(29,'Gm6/Bb'),(39,'D'),(43,'C'),(47,'Bb'),(51,'A'),(55,'Gm6')],
 'fin2': [(3,'A7'),(47,'Dm')],
}

CAP = {
 1: ("Dm, Dm/C, Gm6/Bb, then A7 with the F on top (the flat 13) resolving to E.",
     "Dm, Dm/C, Gm6/Bb e A7 com o Fá em cima (13ª menor) resolvendo no Mi."),
 2: ("The bass walks C, B, Bb into Gm6/Bb, then drops to G for Gm6.",
     "O baixo desce Dó, Si, Sib até o Gm6/Bb e cai no Sol do Gm6."),
 3: ("Chromatic climb on the low E string (E F F# G G#) into G#°, then A7 and A7/G.",
     "Subida cromática no Mi grave (Mi, Fá, Fá#, Sol, Sol#) até o G#°, depois A7 e A7/G."),
 4: ("The caidinha: Dm with the bass falling D, C, B, then Gm6/Bb, A7, A7/C#, Dm.",
     "A caidinha: Dm com o baixo caindo Ré, Dó, Si, depois Gm6/Bb, A7, A7/C#, Dm."),
 4.5: ("Line 4: like line 2, but the bass goes straight from G to G#, then A7, A7/C#, Dm.",
       "Frase 4: como a frase 2, mas o baixo vai direto do Sol pro Sol#, depois A7, A7/C#, Dm."),
 5: ("Chromatic climb from the open A up to D#, the Eb° arpeggio, then D7 and D7/C.",
     "Subida cromática do Lá solto até o Ré#, arpejo de Eb°, depois D7 e D7/C."),
 6: ("Hold the G minor shape (open D, G and B strings at fret 3). The bass goes Bb, A, G, F#, F, G, F, then open E for C7/E.",
     "Segure a forma de Sol menor (Ré solta, cordas Sol e Si na casa 3). O baixo faz Sib, Lá, Sol, Fá#, Fá, Sol, Fá e cai no Mi solto (C7/E)."),
 7: ("C7 with the bass alternating E, G, C, G (no open high e), then F, Gm6/Bb, A7, Dm.",
     "C7 com o baixo alternando Mi, Sol, Dó, Sol (sem a primeira corda solta), depois F, Gm6/Bb, A7, Dm."),
 8: ("Line 1. Chromatic bass D, C#, C, B, Bb, A, G.",
     "Frase 1. Baixo cromático Ré, Dó#, Dó, Si, Sib, Lá, Sol."),
 9: ("Climb to G#, then the G#° arpeggio he names in the lesson: G#, B, D, F, G#, B, D. It lands on A7. The D can be the open D string instead of A string fret 5. Only verse 1 has this arpeggio.",
     "Sobe até o Sol#, depois o arpejo de G#° que ele canta na aula: Sol#, Si, Ré, Fá, Sol#, Si, Ré. Cai no A7. O Ré pode ser a corda Ré solta no lugar da casa 5 da corda Lá. Só a primeira parte tem esse arpejo."),
 10: ("Descending baixaria over A7: G# A G F E D C# Bb A, up the diminished chord G# B D F, then E C# A G F, landing on Dm/F.",
      "Baixaria descendente sobre o A7: Sol# Lá Sol Fá Mi Ré Dó# Sib Lá, sobe o diminuto Sol# Si Ré Fá, depois Mi Dó# Lá Sol Fá, chegando no Dm/F."),
 11: ("Line 2. Bass F, A, D, C#, C for Dm/C, then D, C#, C, B, Bb chromatic into Gm6/Bb.",
      "Frase 2. Baixo Fá, Lá, Ré, Dó#, Dó no Dm/C, depois Ré, Dó#, Dó, Si, Sib cromático até o Gm6/Bb."),
 12: ("Climb to G#°, then A7, A7/C# (pinky on B string fret 5) and Dm.",
      "Subida até o G#°, depois A7, A7/C# (mínimo na casa 5 da corda Si) e Dm."),
 13: ("Bass E, G, C, B, Bb into C7/Bb, back to C7, then F.",
      "Baixo Mi, Sol, Dó, Si, Sib até o C7/Bb, volta ao C7 e vai pro F."),
 14: ("From F, jump to D and go down chromatically: D, C#, C, B, Bb (Gm6/Bb), then A7 and Dm.",
      "Do F, pula pro Ré e desce cromático: Ré, Dó#, Dó, Si, Sib (Gm6/Bb), depois A7 e Dm."),
 'c2rise': ("Same G minor bass as before down to F, then it rises G, A, Bb into C7. (In the lesson he also plays a B before C.)",
            "O mesmo baixo de Sol menor até o Fá, depois sobe Sol, Lá, Sib até o C7. (Na aula ele ainda passa pelo Si antes do Dó.)"),
 16: ("Bass G, C, B, Bb into C7/Bb, back to C7, then F.",
      "Baixo Sol, Dó, Si, Sib até o C7/Bb, volta ao C7 e vai pro F."),
 17: ("Right after F, all chromatic from E: E, Eb, D, C#, C, B, Bb (Gm6/Bb), then A7 and Dm.",
      "Logo depois do F, tudo cromático a partir do Mi: Mi, Mib, Ré, Dó#, Dó, Si, Sib (Gm6/Bb), depois A7 e Dm."),
 'v2a': ("Climb to G#°, picked from the chord shape this time (not the single-note arpeggio), then A7 and A7/C#.",
         "Subida até o G#°, desta vez dedilhando a forma do acorde (sem o arpejo de notas soltas), depois A7 e A7/C#."),
 'v2b': ("Line 2, shortened: bass F, A, D, C, B, Bb, then A, G into Gm6.",
         "Frase 2, mais curta: baixo Fá, Lá, Ré, Dó, Si, Sib, depois Lá, Sol até o Gm6."),
 'fin1': ("Bass D, C#, C, B, Bb as in verse 1. On the first pass it then walks D, C, Bb, A into Gm6; later passes go straight Bb, A, G. Then climb to G#° (chord shape), A7, A7/C#, as in verse 2.",
          "Baixo Ré, Dó#, Dó, Si, Sib como na primeira parte. Na primeira volta ele anda Ré, Dó, Sib, Lá até o Gm6; nas outras vai direto Sib, Lá, Sol. Depois sobe até o G#° (forma do acorde), A7, A7/C#, como na segunda parte."),
 'fin2': ("The baixaria, now ending B, D, F, E, C#, Bb, A, G, F, E, then D (Dm). It changes a little each pass.",
          "A baixaria, agora terminando Si, Ré, Fá, Mi, Dó#, Sib, Lá, Sol, Fá, Mi e Ré (Dm). Muda um pouco a cada volta."),
}

SECTIONS = [
 dict(id='intro-a', name=('Intro, part A','Introdução, parte A'), note=('Same harmony as the verse.','Mesma harmonia da primeira parte.'), blocks=[1,2,3,4,4.5]),
 dict(id='intro-b', name=('Intro, part B','Introdução, parte B'), note=('Same harmony as the chorus.','Mesma harmonia do refrão.'), blocks=[5,6,7]),
 dict(id='verse', name=('Verse 1','Primeira parte'), cue='Deixe-me ir…', blocks=[8,9,10,11,12]),
 dict(id='chorus', name=('Chorus 1','Refrão 1'), cue='Quero assistir ao sol nascer…', note=('Starts like intro part B; the ending changes.','Começa como a parte B da introdução; o final muda.'), blocks=[5,6,13,14]),
 dict(id='verse-2', name=('Verse 2','Segunda parte'), note=('Like verse 1, with the G#° picked from the chord shape and a shorter line 2.','Como a primeira parte, com o G#° dedilhado na forma do acorde e a frase 2 mais curta.'), blocks=[8,'v2a',10,'v2b',12]),
 dict(id='chorus-2', name=('Chorus 2','Refrão 2'), note=('Starts like chorus 1; the bass rises to C7 and the ending is chromatic from E.','Começa como o refrão 1; o baixo sobe até o C7 e o final é cromático a partir do Mi.'), blocks=[5,'c2rise',16,17]),
 dict(id='outro', name=('Final verse','Última parte'), note=('Played four times. Slow down on the last pass and end on Dm.','Tocada quatro vezes. Na última, segure o andamento e termine no Dm.'), blocks=['fin1','fin2']),
]

def chord_row(toks, width):
    row = [' '] * width
    for col, lab in toks:
        for k, ch in enumerate(lab):
            assert row[col + k] == ' ', (toks, col, lab)
            row[col + k] = ch
    return ''.join(row).rstrip()

secs = []
for s in SECTIONS:
    bl = []
    for n in s['blocks']:
        tab = B[n]
        assert len({len(x) for x in tab}) == 1, n
        bl.append(dict(ch=chord_row(CH[n], len(tab[0]) + 10), tab=tab, cap=dict(en=CAP[n][0], pt=CAP[n][1])))
    d = dict(id=s['id'], name=dict(en=s['name'][0], pt=s['name'][1]), blocks=bl)
    if 'note' in s: d['note'] = dict(en=s['note'][0], pt=s['note'][1])
    if 'cue' in s: d['cue'] = s['cue']
    secs.append(d)
js = 'const SECTIONS = ' + json.dumps(secs, ensure_ascii=False, indent=1) + ';\n'

# plain-text version (English), generated from the same data
SHAPES = [('Dm','x x 0 2 3 1'),('Dm/C','x 3 0 2 3 1'),('Dm/B','x 2 0 2 3 1'),('Dm/A','x 0 0 2 3 1'),('Dm/F','1 x 0 2 3 x'),
          ('Gm6/Bb','x 1 2 0 3 0'),('Gm6','3 x 2 3 3 x'),('G#°','4 x 3 4 3 x'),('A7(b13)','x 0 2 0 2 1'),('A7','x 0 2 0 2 0'),
          ('A7/G','3 x 2 0 2 x'),('A7/C#','x 4 2 0 5 x'),('D7','x x 0 2 1 2'),('D7/C','x 3 0 2 1 2'),('Eb°','x x 1 2 1 2'),
          ('Gm/Bb','x 1 0 3 3 x'),('Gm/A','x 0 0 3 3 x'),('Gm','3 x 0 3 3 x'),('Gm/F#','2 x 0 3 3 x'),('Gm/F','1 x 0 3 3 x'),
          ('C7/E','0 x 2 3 1 x'),('C7/G','3 x 2 3 1 x'),('C7','x 3 2 3 1 x'),('C7/Bb','x 1 2 0 1 x'),('F','1 3 3 2 1 1')]
rule = '-' * 79
t = ["PRECISO ME ENCONTRAR — Candeia (recorded by Cartola)",
     "6-string guitar. Baixaria by Dino 7 Cordas, adapted by Fabio Machado.",
     "Performance: https://www.youtube.com/watch?v=ma8DkQ2TELA",
     "Lesson:      https://www.youtube.com/watch?v=oB7fLbsBNG4",
     "Key Dm · standard tuning (E A D G B E) · samba-canção, thumb on the bass, fingers on the chords.",
     "Spacing shows the order of notes, not their length. Play along with the video.",
     "Page with chord diagrams: https://grigolin.org/garden/preciso-me-encontrar/", "",
     rule, "CHORD SHAPES (low E to high e, x = not played)", rule]
half = (len(SHAPES) + 1) // 2
for a, b in zip(SHAPES[:half], SHAPES[half:] + [('', '')]):
    t.append(f"{a[0]:<9} {a[1]:<14}  {b[0]:<9} {b[1]}".rstrip())
t.append("(Gm6/Bb is Em7(b5)/Bb on Cifra Club: same notes.)")
for s in secs:
    t += ['', rule, s['name']['en'].upper() + (f"  ({s['cue']})" if 'cue' in s else ''), rule]
    if 'note' in s: t.append(s['note']['en'])
    for b in s['blocks']:
        t += ['', b['cap']['en'], b['ch'], *b['tab']]
open(os.path.join(OUT, 'tab.txt'), 'w').write('\n'.join(t) + '\n')

# page: template + SECTIONS + English pre-render
t = open(os.path.join(HERE, 'page.tmpl')).read()
shapes = dict(re.findall(r"'([^']+)':'([x0-9]{6})'", t[t.index('const SHAPES'):t.index('};', t.index('const SHAPES'))]))
esc = lambda s: html.escape(s, quote=True)
tabline = lambda l: f'<span class="s">{esc(l[:2])}</span>' + re.sub(r'\d+', lambda m: f'<span class="n">{m.group()}</span>', esc(l[2:]))
def chordline(l):
    return re.sub(r'(\S+)|(\s+)', lambda m: m.group(2) if m.group(2) else
                  (f'<span class="c" data-c="{esc(m.group(1))}">{esc(m.group(1))}</span>' if m.group(1) in shapes else f'<span class="w">{esc(m.group(1))}</span>'), l)
song = ''
for s in secs:
    head = f'<h2>{esc(s["name"]["en"])}' + (f'<span class="cue">{esc(s["cue"])}</span>' if 'cue' in s else '') + '</h2>' + (f'<p class="note">{esc(s["note"]["en"])}</p>' if 'note' in s else '')
    parts = ''.join(f'<div class="part"><p>{esc(b["cap"]["en"])}</p><pre>{chordline(b["ch"])}\n' + '\n'.join(map(tabline, b['tab'])) + '</pre></div>' for b in s['blocks'])
    song += f'<section id="{s["id"]}">{head}{parts}</section>'
def i18n(key):
    m = re.search(r"\n  en: \{.*?\b" + key + r": '((?:[^'\\]|\\.)*)'", t, re.S)
    return m.group(1).replace("\\'", "'")
out = t.replace('/* SONG_DATA */', js.rstrip()).replace('SONG_STATIC', song).replace('INTRO_STATIC', i18n('intro')).replace('CREDITS_STATIC', i18n('credits'))
assert 'STATIC' not in out
open(os.path.join(OUT, 'index.html'), 'w').write(out)
print('ok:', sum(len(s['blocks']) for s in secs), 'blocks,', len(out), 'bytes')
