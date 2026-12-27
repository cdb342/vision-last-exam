Restore a damaged concordance for two pages of a historical Japanese book. The index stores short sequences of characters, not necessarily whole words. The page images A.jpg and B.jpg contain vertical cursive text. Read in context. Do not translate, modernize the historical spelling or infer missing voicing marks.

Each line below is one damaged index entry. It gives the page and four [x,y] anchors in reading order. Each anchor is the center of the annotation rectangle for one written character. It need not land on ink. Coordinates are original image pixels from the upper left, x rightward, y downward, indexed from zero. A sequence may include the end of one word and the start of the next. Map historical variant forms to standard hiragana according to their kana value. These selected positions use only the following unvoiced full-size characters, including nasal ん.

あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをん

Write /workspace/answer.json as a JSON list of 14 strings, one per entry in the order below. Each string must have exactly four characters from this alphabet, without spaces or punctuation. All 56 characters must match the archival readings exactly, in order. A single wrong character fails the task. No alignment shifts are applied.

1. A [[1557, 2726], [1557, 2833], [1550, 2919], [1558, 3005]]
2. A [[1411, 2931], [1421, 3021], [1418, 3116], [1411, 3184]]
3. A [[1255, 2074], [1253, 2185], [1260, 2270], [1256, 2338]]
4. A [[818, 2168], [830, 2247], [819, 2330], [828, 2428]]
5. A [[525, 653], [521, 760], [530, 865], [525, 941]]
6. A [[401, 1474], [401, 1566], [392, 1650], [387, 1754]]
7. A [[230, 995], [229, 1109], [231, 1182], [236, 1296]]
8. B [[1955, 1303], [1957, 1392], [1962, 1465], [1961, 1571]]
9. B [[1799, 472], [1794, 553], [1795, 667], [1809, 766]]
10. B [[1076, 2676], [1076, 2782], [1090, 2886], [1090, 2997]]
11. B [[923, 1038], [930, 1159], [923, 1256], [922, 1360]]
12. B [[780, 2390], [792, 2478], [786, 2585], [779, 2679]]
13. B [[203, 1214], [214, 1297], [201, 1390], [213, 1499]]
14. B [[209, 2650], [207, 2748], [206, 2873], [202, 2975]]

Submit a single UTF-8 JSON file (at most 1 MiB) with unique object keys and finite numbers. Use exactly the stated schema. Object key order and whitespace do not matter.
