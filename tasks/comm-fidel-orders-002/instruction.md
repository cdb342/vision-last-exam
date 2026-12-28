A collection catalogues handwritten Ethiopic by the order of each written syllable within its series. In this script the same basic letter changes shape to indicate different vowels or the sixth-order form. Recover the sequence of column numbers in each line without skipping any letters. Use the actual written form even when two forms could sound alike.

A.png and B.png each show eight independent lines from top to bottom. Read each line from left to right. Count every syllabic letter once. Ignore the Ethiopic word separator ፡, including when one dot is faint or merges with the other. Ignore stray specks. Small feet, loops, internal gaps and strokes attached to a letter can distinguish the orders. Preserve fragmentary words at both ends. The scans were binarized by the source project.

All 197 syllabic letters are scored. Each reported digit corresponds to exactly one letter.

Here is the lookup table. Each row is a series in column order 1 through 7. For example, the printed text ማም፡ሌ would give "465". Use the columns, without copying any letters. If you transcribe a letter to Unicode first, its column in this table equals 1 + (ord(letter) % 8). All target letters belong to these rows.

|1|2|3|4|5|6|7|
|---|---|---|---|---|---|---|
|ሀ|ሁ|ሂ|ሃ|ሄ|ህ|ሆ|
|ለ|ሉ|ሊ|ላ|ሌ|ል|ሎ|
|ሐ|ሑ|ሒ|ሓ|ሔ|ሕ|ሖ|
|መ|ሙ|ሚ|ማ|ሜ|ም|ሞ|
|ሠ|ሡ|ሢ|ሣ|ሤ|ሥ|ሦ|
|ረ|ሩ|ሪ|ራ|ሬ|ር|ሮ|
|ሰ|ሱ|ሲ|ሳ|ሴ|ስ|ሶ|
|ሸ|ሹ|ሺ|ሻ|ሼ|ሽ|ሾ|
|ቀ|ቁ|ቂ|ቃ|ቄ|ቅ|ቆ|
|ቐ|ቑ|ቒ|ቓ|ቔ|ቕ|ቖ|
|በ|ቡ|ቢ|ባ|ቤ|ብ|ቦ|
|ቨ|ቩ|ቪ|ቫ|ቬ|ቭ|ቮ|
|ተ|ቱ|ቲ|ታ|ቴ|ት|ቶ|
|ቸ|ቹ|ቺ|ቻ|ቼ|ች|ቾ|
|ኀ|ኁ|ኂ|ኃ|ኄ|ኅ|ኆ|
|ነ|ኑ|ኒ|ና|ኔ|ን|ኖ|
|ኘ|ኙ|ኚ|ኛ|ኜ|ኝ|ኞ|
|አ|ኡ|ኢ|ኣ|ኤ|እ|ኦ|
|ከ|ኩ|ኪ|ካ|ኬ|ክ|ኮ|
|ኸ|ኹ|ኺ|ኻ|ኼ|ኽ|ኾ|
|ወ|ዉ|ዊ|ዋ|ዌ|ው|ዎ|
|ዐ|ዑ|ዒ|ዓ|ዔ|ዕ|ዖ|
|ዘ|ዙ|ዚ|ዛ|ዜ|ዝ|ዞ|
|ዠ|ዡ|ዢ|ዣ|ዤ|ዥ|ዦ|
|የ|ዩ|ዪ|ያ|ዬ|ይ|ዮ|
|ደ|ዱ|ዲ|ዳ|ዴ|ድ|ዶ|
|ዸ|ዹ|ዺ|ዻ|ዼ|ዽ|ዾ|
|ጀ|ጁ|ጂ|ጃ|ጄ|ጅ|ጆ|
|ገ|ጉ|ጊ|ጋ|ጌ|ግ|ጎ|
|ጘ|ጙ|ጚ|ጛ|ጜ|ጝ|ጞ|
|ጠ|ጡ|ጢ|ጣ|ጤ|ጥ|ጦ|
|ጨ|ጩ|ጪ|ጫ|ጬ|ጭ|ጮ|
|ጰ|ጱ|ጲ|ጳ|ጴ|ጵ|ጶ|
|ጸ|ጹ|ጺ|ጻ|ጼ|ጽ|ጾ|
|ፀ|ፁ|ፂ|ፃ|ፄ|ፅ|ፆ|
|ፈ|ፉ|ፊ|ፋ|ፌ|ፍ|ፎ|
|ፐ|ፑ|ፒ|ፓ|ፔ|ፕ|ፖ|

Required lengths from top to bottom on each plate
A   10 13 11 11 18 11 11 12
B   12 12 13 11 14 11 15 12

Write /workspace/answer.json as a JSON object with exactly two keys "A" and "B". Each value must be an array of eight strings of digits 1 through 7, in line order. Every length and every digit must match exactly.

Submit a single UTF-8 JSON file (at most 1 MiB) with unique object keys and finite numbers. Use exactly the stated schema. Object key order and whitespace do not matter.
