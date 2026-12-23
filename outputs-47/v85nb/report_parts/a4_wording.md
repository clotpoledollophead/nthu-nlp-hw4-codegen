**(2) 針對 test 敘述的調整：先用規則，最後全部改成 prompt**

有些題目幾乎所有候選都錯，原因是同一個用詞被讀錯。這時多取樣、多投票都沒有用。我先後用過兩種方法：

- **輸出形式規則（版本 45–80）**：依用詞檢查候選的輸出，違反的不計票。它只能從已有的候選中挑選；正確的候選很少時，答案就只靠一兩份程式。
- **用詞說明（版本 69 起，版本 85 全面採用）**：在 prompt 中說明這個用詞的意思，題目仍由模型解。

版本 85 把原本靠規則或改寫處理的 16 題全部改成說明，請三個模型重新回答。下表是輸出與最後採用的答案相同的候選份數，順序為 7B（40 份）／Qwen3-8B（4 份，自我修正前）／Qwen3.5-9B（4 份）：

| 敘述中的用詞 | 說明前 | 說明後 |
|---|---:|---:|
| the maximum of similar indices in two lists of tuples | {B951} | {A951} |
| counting a standalone list as one | {B143} | {A143} |
| has all k elements | {B26} | {A26} |
| list out … individually using map function | {B857} | {A857} |
| (key,distinct_values...,count) tuples | {B243} | {A243} |
| count distinct … for each … | {B709} | {A709} |
| return distinct pairs（沒有指定順序） | {B490} | {A490} |
| into [{id:{name:value}},...] | {B391} | {A391} |
| return (year,month,day) string tuples | {B906} | {A906} |
| sort each sublist … using lambda function | {B104} | {A104} |
| to camel case string | {B411} | {A411} |
| add the given list to the given tuples | {B106} | {A106} |
| one tuple is a subset of another tuple | {B651} | {A651} |
| is even or odd（字首是否大寫） | {B387} | {A387} |
| find the location … where the pattern occurs | {B534} | {A534} |
| retaining duplicates | {B374} | {A374} |

{WORDING_RESULT}

較早的 8 題也用同樣的方法，效果比較不一致，因為有些題目難在解法，不在用詞：

| 敘述中的用詞 | 說明前 | 說明後 |
|---|---:|---:|
| return whitespace-separated words | 0／–／– | 40／4／4 |
| from arguments (sale,cost)，但 signature 的參數順序相反 | 4／0／0 | 40／4／4 |
| collect each tuple position across a matrix | 0／1／0 | 24／3／3 |
| additions of A to itself | 2／0／2 | 14／4／2 |
| entries can be removed from either end | 0／0／2 | 2／4／3 |
| lucky sieve numbers | 0／0／0 | 0／0／1 |
| swapping one character from each string | 0／0／0 | 0／0／1 |
| 參數名稱與 signature 不同（另一題，答案沒有改變） | 33／4／2 | 5／4／0 |

兩張表的答案都是依敘述判斷，能窮舉的題目用另外寫的窮舉程式核對，不是標準答案。lucky numbers 只靠自我修正後的 1 份與 Qwen3.5-9B 的 1 份選對，交換字元的題目仍然答錯（後來由搜尋步驟修正，見下方），最後一題的 7B 反而變差。

