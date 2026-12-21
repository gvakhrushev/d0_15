# Когда три раздела D0 были публично доступны

Проверено 21 декабря 2026 года. Репозиторий [gvakhrushev/d0_15](https://github.com/gvakhrushev/d0_15).

[GH Archive](https://www.gharchive.org/) сохраняет события из публичной ленты GitHub. В каждом из двух архивов найдено событие PushEvent с флагом public, именем репозитория и идентификатором коммита. Для файлов именно этих коммитов проверены идентификаторы Git blob. Время события даёт верхнюю границу для даты первой публикации.

| Время UTC | Событие и архив | Ветка | Содержание |
|---|---|---|---|
| 6 июня 2026, 16:19:24 | [12922477273](https://data.gharchive.org/2026-06-06-16.json.gz) | main | [Книга V, рамки задачи](https://github.com/gvakhrushev/d0_15/blob/a54d1623f2bb7172c859bd7aebfc886bdd06d679/99_PRESERVED_SOURCE/D0_MAIN_GOLDEN_PASS30/books/BOOK_V_MATHEMATICS_GOLDEN_PASS30.txt#L260-L280), [Навье — Стокс](https://github.com/gvakhrushev/d0_15/blob/a54d1623f2bb7172c859bd7aebfc886bdd06d679/99_PRESERVED_SOURCE/D0_MAIN_GOLDEN_PASS30/books/BOOK_V_MATHEMATICS_GOLDEN_PASS30.txt#L580-L594), [Риман](https://github.com/gvakhrushev/d0_15/blob/a54d1623f2bb7172c859bd7aebfc886bdd06d679/99_PRESERVED_SOURCE/D0_MAIN_GOLDEN_PASS30/books/BOOK_V_MATHEMATICS_GOLDEN_PASS30.txt#L648-L679), [BSD](https://github.com/gvakhrushev/d0_15/blob/a54d1623f2bb7172c859bd7aebfc886bdd06d679/99_PRESERVED_SOURCE/D0_MAIN_GOLDEN_PASS30/books/BOOK_V_MATHEMATICS_GOLDEN_PASS30.txt#L692-L722) |
| 4 июля 2026, 12:49:10 | [14334358600](https://data.gharchive.org/2026-07-04-12.json.gz) | center-attack-2026-07-02 | Книга II с явными ограничениями для [Навье — Стокса](https://github.com/gvakhrushev/d0_15/blob/742eb28f94b1ec906784cb2c9c8e8780bbf11feb/01_BOOKS/BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#L1864-L1876), [Римана](https://github.com/gvakhrushev/d0_15/blob/742eb28f94b1ec906784cb2c9c8e8780bbf11feb/01_BOOKS/BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#L1930-L1945), [BSD](https://github.com/gvakhrushev/d0_15/blob/742eb28f94b1ec906784cb2c9c8e8780bbf11feb/01_BOOKS/BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#L1994-L2012) и три модуля Lean |

События подтверждают публичную доступность на указанные даты. Они не устанавливают непрерывность доступа, попадание в поисковый индекс, обучающий корпус или кэш, чтение конкретным агентом и использование при построении доказательства.

## Что сопоставлялось

- Для Навье — Стокса [описание поиска OpenAI](https://openai.com/index/navier-stokes-solution/) указывает доступ к кэшированной версии интернета, использование решения для уравнений Эйлера и обмен результатами групп.
- Для гипотезы Римана [заметка Левента Альпёге, с. 3–4](https://alpo.ge/remark.pdf#page=3) содержит датированную историю идей, в том числе определитель Степанова и переход к суммам по степеням простых.
- Для BSD [рукопись, с. 2–4](https://www.alphaxiv.org/abs/2612.birch-and-swinnerton-dyer-rank-conjecture.pdf#page=2) разделяет два неравенства и указывает предшествующие работы Местра и Бобера. Применение треугольных весов к графу D0 в нашем обсуждении 21 декабря является ретроспективной иллюстрацией.

В проверенных публикациях и доступных репозиториях доказательств не найдено прямой ссылки на D0 или переноса конкретной леммы из указанных файлов. Это ограниченный поиск по открытым материалам. Для вывода о влиянии потребовалась бы независимая связь между публикацией D0 и действиями участников поиска.

## Повторная проверка публикации

Код проверен на Python 3 со стандартной библиотекой. Он читает два сжатых почасовых архива и пять исходных файлов с GitHub. Ссылки на архивы ведут к крупным файлам gzip. Проверка не требует локальной копии репозитория.

```python
import gzip, hashlib, json, urllib.request
from concurrent.futures import ThreadPoolExecutor

repo = "gvakhrushev/d0_15"
lean = "09_LEAN_FORMALIZATION/D0/"
checks = [
    ("2026-06-06-16", "12922477273", "a54d1623f2bb7172c859bd7aebfc886bdd06d679", {
        "99_PRESERVED_SOURCE/D0_MAIN_GOLDEN_PASS30/books/BOOK_V_MATHEMATICS_GOLDEN_PASS30.txt": "de9ddebb4df6d9b5b59e2f47bf53fd862d9dd338",
    }),
    ("2026-07-04-12", "14334358600", "742eb28f94b1ec906784cb2c9c8e8780bbf11feb", {
        "01_BOOKS/BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md": "f12a4aae9bf391b7aceaff95a93bfcc244d74c36",
        lean + "Dynamics/LatticeHydroNoBlowup.lean": "6fa2b51b39445092dfb27b7f3ad6cd0ffb530393",
        lean + "Spectral/CriticalAxisM1.lean": "8443e0649d904ab19b0c040a804c0cae2421171f",
        lean + "Synthesis/BSDRankNullityPassport.lean": "6b1c7f0ee3581f6b71443177fc99a9b3bdeb71a4",
    }),
]

def read(url):
    req = urllib.request.Request(url, headers={"User-Agent": "D0-publication-history"})
    return urllib.request.urlopen(req, timeout=45)

def check(item):
    hour, event_id, sha, files = item
    with read("https://data.gharchive.org/" + hour + ".json.gz") as resp, gzip.GzipFile(fileobj=resp) as lines:
        for line in lines:
            if event_id.encode() not in line:
                continue
            event = json.loads(line)
            if event["id"] != event_id:
                continue
            if not (event["repo"]["name"] == repo and event["type"] == "PushEvent"
                    and event["public"] and event["payload"]["head"] == sha):
                raise ValueError(event_id)
            print(event["created_at"], event_id, sha, event["payload"]["ref"])
            break
        else:
            raise LookupError(event_id)
    for path, expected in files.items():
        with read(f"https://raw.githubusercontent.com/{repo}/{sha}/{path}") as resp:
            data = resp.read()
        blob = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
        if blob != expected:
            raise ValueError(path)
        print("OK", blob, path)

with ThreadPoolExecutor(2) as pool:
    list(pool.map(check, checks))
```
