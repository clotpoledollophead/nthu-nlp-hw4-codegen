# V21 errors on the 131-task benchmark: 23 wrong, 14 with no correct candidate

## MBPP/574 (dev) - NO correct candidate

Write a function to find the surface area of a cylinder.

Implement this Python function:
def surfacearea_cylinder(r, h):

Tests:
```python
assert surfacearea_cylinder(10,5)==942.45
assert surfacearea_cylinder(4,5)==226.18800000000002
assert surfacearea_cylinder(4,10)==351.848
```
Groups (size, correct, outputs) of 18 candidates; 0 failed:
- 16 bad [942.4777961, 226.1946711, 351.8583772]
-  1 bad [376.9911184, 75.39822369, 75.39822369]
-  1 bad [942.4777961, 301.5928947, 552.920307]

Winning code:
```python
import math
def surfacearea_cylinder(r, h):
  surface_area = 2 * math.pi * r * (r + h)
  return surface_area
```

## MBPP/580 (dev) - NO correct candidate

Write a function to remove uneven elements in the nested mixed tuple.

Implement this Python function:
def extract_even(test_tuple):

Tests:
```python
assert extract_even((4, 5, (7, 6, (2, 4)), 6, 8)) == (4, (6, (2, 4)), 6, 8)
assert extract_even((5, 6, (8, 7, (4, 8)), 7, 9)) == (6, (8, (4, 8)))
assert extract_even((5, 6, (9, 8, (4, 6)), 8, 10)) == (6, (8, (4, 6)), 8, 10)
```
Groups (size, correct, outputs) of 18 candidates; 9 failed:
-  7 bad [[4, 6, 8], [6], [6, 8, 10]]
-  1 bad [[[7, 6, [2, 4]], 4, [[2, 4], 6, [2, 4]], 6, 8], [[8, 7, [4, 8]], 6, [[4, 8], 8, [4, 8]]], [[9, 8, [4, 6]], 6, [[4, 6], 8, [4, 6]], 8, 10]]
-  1 bad [[4, 5, [7, 6, [2, 4]], 6, 8], [5, 6, [8, 7, [4, 8]], 7, 9], [5, 6, [9, 8, [4, 6]], 8, 10]]

Winning code:
```python
def extract_even(test_tuple):
  res = tuple(filter(lambda x: isinstance(x, int) and x % 2 == 0, test_tuple))
  return res
```

## MBPP/584 (dev) - NO correct candidate

Write a function to find the first adverb ending with ly and its positions in a given string.

Implement this Python function:
def find_adverbs(text):

Tests:
```python
assert find_adverbs("Clearly, he has no excuse for such behavior.") == '0-7: Clearly'
assert find_adverbs("Please handle the situation carefuly") == '28-36: carefuly'
assert find_adverbs("Complete the task quickly") == '18-25: quickly'
```
Groups (size, correct, outputs) of 18 candidates; 1 failed:
-  4 bad [[["Clearly"], [[0, 7]]], [["carefuly"], [[28, 36]]], [["quickly"], [[18, 25]]]]
-  4 bad [[["Clearly", 0]], [["carefuly", 28]], [["quickly", 18]]]
-  3 bad [[["Clearly"], [0]], [["carefuly"], [28]], [["quickly"], [18]]]
-  1 bad [null, null, null]
-  1 bad [[["Clearly", 0, 7]], [["carefuly", 28, 36]], [["quickly", 18, 25]]]

Winning code:
```python
import re
def find_adverbs(text):
  adverbs = re.findall(r"\w+ly", text)
  positions = [(m.start(0), m.end(0)) for m in re.finditer(r"\w+ly", text)]
  return adverbs, positions
```

## MBPP/590 (dev) - NO correct candidate

Write a function to convert polar coordinates to rectangular coordinates.

Implement this Python function:
def polar_rect(x, y):

Tests:
```python
assert polar_rect(3,4)==((5.0, 0.9272952180016122), (-2+2.4492935982947064e-16j))
assert polar_rect(4,7)==((8.06225774829855, 1.0516502125483738), (-2+2.4492935982947064e-16j))
assert polar_rect(15,17)==((22.67156809750927, 0.8478169733934057), (-2+2.4492935982947064e-16j))
```
Groups (size, correct, outputs) of 18 candidates; 3 failed:
-  7 bad [[-1.960930863, -2.270407486], [3.015609017, 2.627946395], [-4.127450071, -14.42096238]]
-  4 bad [[5, 0.927295218], [8.062257748, 1.051650213], [22.6715681, 0.8478169734]]
-  4 bad [[2.992692151, 0.2092694212], [3.970184607, 0.4874773736], [14.34457134, 4.385575571]]

Winning code:
```python
import math
def polar_rect(x, y):
  return (x * math.cos(y), x * math.sin(y))
```

## MBPP/595 (dev) - NO correct candidate

Write a python function to count minimum number of swaps required to convert one binary number represented as a string to another.

Implement this Python function:
def min_Swaps(str1, str2):

Tests:
```python
assert min_Swaps("1101","1110") == 1
assert min_Swaps("111","000") == "Not Possible"
assert min_Swaps("111","110") == "Not Possible"
```
Groups (size, correct, outputs) of 18 candidates; 1 failed:
-  7 bad [1, 1, 0]
-  2 bad [1, -1, -1]
-  2 bad [0, -1, -1]
-  1 bad [1, 2, 1]
-  1 bad [0, 1, 0]

Winning code:
```python
def min_Swaps(str1, str2):
  if len(str1) != len(str2):
    return -1
  count = 0
  for i in range(len(str1)):
    if str1[i] != str2[i]:
      count += 1
  return count // 2
```

## MBPP/603 (train) - NO correct candidate

Write a function to get all lucid numbers smaller than or equal to a given integer.

Implement this Python function:
def get_ludic(n):

Tests:
```python
assert get_ludic(10) == [1, 2, 3, 5, 7]
assert get_ludic(25) == [1, 2, 3, 5, 7, 11, 13, 17, 23, 25]
assert get_ludic(45) == [1, 2, 3, 5, 7, 11, 13, 17, 23, 25, 29, 37, 41, 43]
```
Groups (size, correct, outputs) of 12 candidates; 2 failed:
-  5 bad [[2, 3, 5, 7], [2, 3, 5, 7, 11, 13, 17, 19, 23], [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43]]
-  1 bad [[1, 2, 4], [1, 2, 4, 12], [1, 2, 4, 12]]
-  1 bad [[3, 7, 16, 29], [3, 7, 16, 29, 56, 79, 120, 153, 208], [3, 7, 16, 29, 56, 79, 120, 153, 208, 291, 342, 445, 534, 603]]
-  1 bad [[3, 4, 6, 8], [3, 4, 6, 8, 12, 14, 18, 20, 24], [3, 4, 6, 8, 12, 14, 18, 20, 24, 30, 32, 38, 42, 44]]
-  1 bad [[1, 2, 3, 4, 5, 6, 7, 8, 9, 10], [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25], [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45]]

Winning code:
```python
def get_ludic(n):
  prime = [True] * (n + 1)
  p = 2
  while (p * p <= n):
    if (prime[p] == True):
      for i in range(p * p, n + 1, p):
        prime[i] = False
    p += 1
  prime[0], prime[1] = False, False
  ludic = []
  for p in range(n + 1):
    if prime[p]:
      ludic.append(p)
  return ludic
```

## MBPP/610 (train) - a correct candidate exists

Write a python function which takes a list and returns a list with the same elements, but the k'th element removed.

Implement this Python function:
def remove_kth_element(list1, L):

Tests:
```python
assert remove_kth_element([1,1,2,3,4,4,5,1],3)==[1, 1, 3, 4, 4, 5, 1]
assert remove_kth_element([0, 0, 1, 2, 3, 4, 4, 5, 6, 6, 6, 7, 8, 9, 4, 4],4)==[0, 0, 1, 3, 4, 4, 5, 6, 6, 6, 7, 8, 9, 4, 4]
assert remove_kth_element([10, 10, 15, 19, 18, 18, 17, 26, 26, 17, 18, 10],5)==[10,10,15,19, 18, 17, 26, 26, 17, 18, 10]
```
Groups (size, correct, outputs) of 12 candidates; 1 failed:
-  7 bad [[1, 1, 2, 4, 4, 5, 1], [0, 0, 1, 2, 4, 4, 5, 6, 6, 6, 7, 8, 9, 4, 4], [10, 10, 15, 19, 18, 17, 26, 26, 17, 18, 10]]
-  4 OK  [[1, 1, 3, 4, 4, 5, 1], [0, 0, 1, 3, 4, 4, 5, 6, 6, 6, 7, 8, 9, 4, 4], [10, 10, 15, 19, 18, 17, 26, 26, 17, 18, 10]]

Winning code:
```python
def remove_kth_element(list1, L):
  return list1[:L] + list1[L+1:]
```

## MBPP/612 (train) - a correct candidate exists

Write a python function which takes a list of lists, where each sublist has two elements, and returns a list of two lists where the first list has the first element of each sublist and the second one has the second.

Implement this Python function:
def merge(lst):

Tests:
```python
assert merge([['x', 'y'], ['a', 'b'], ['m', 'n']]) == [['x', 'a', 'm'], ['y', 'b', 'n']]
assert merge([[1, 2], [3, 4], [5, 6], [7, 8]]) == [[1, 3, 5, 7], [2, 4, 6, 8]]
assert merge([['x', 'y','z' ], ['a', 'b','c'], ['m', 'n','o']]) == [['x', 'a', 'm'], ['y', 'b', 'n'],['z', 'c','o']]
```
Groups (size, correct, outputs) of 12 candidates; 1 failed:
- 10 bad [[["x", "a", "m"], ["y", "b", "n"]], [[1, 3, 5, 7], [2, 4, 6, 8]], [["x", "a", "m"], ["y", "b", "n"]]]
-  1 OK  [[["x", "a", "m"], ["y", "b", "n"]], [[1, 3, 5, 7], [2, 4, 6, 8]], [["x", "a", "m"], ["y", "b", "n"], ["z", "c", "o"]]]

Winning code:
```python
def merge(lst):
  first_elements = [sublist[0] for sublist in lst]
  second_elements = [sublist[1] for sublist in lst]
  return [first_elements, second_elements]
```

## MBPP/615 (train) - NO correct candidate

Write a function which takes a tuple of tuples and returns the average value for each tuple as a list.

Implement this Python function:
def average_tuple(nums):

Tests:
```python
assert average_tuple(((10, 10, 10, 12), (30, 45, 56, 45), (81, 80, 39, 32), (1, 2, 3, 4)))==[30.5, 34.25, 27.0, 23.25]
assert average_tuple(((1, 1, -5), (30, -15, 56), (81, -60, -39), (-10, 2, 3)))== [25.5, -18.0, 3.75]
assert average_tuple( ((100, 100, 100, 120), (300, 450, 560, 450), (810, 800, 390, 320), (10, 20, 30, 40)))==[305.0, 342.5, 270.0, 232.5]
```
Groups (size, correct, outputs) of 18 candidates; 0 failed:
- 17 bad [[10.5, 44, 58, 2.5], [-1, 23.66666667, -6, -1.666666667], [105, 440, 580, 25]]
-  1 bad [[10.5, 44, 58, 2.5], [-1, 23.67, -6, -1.67], [105, 440, 580, 25]]

Winning code:
```python
def average_tuple(nums):
  averages = [sum(t) / len(t) for t in nums]
  return averages
```

## MBPP/617 (train) - NO correct candidate

Write a function to check for the number of jumps required of given length to reach a point of form (d, 0) from origin in a 2d plane.

Implement this Python function:
def min_Jumps(steps, d):

Tests:
```python
assert min_Jumps((3,4),11)==3.5
assert min_Jumps((3,4),0)==0
assert min_Jumps((11,14),11)==1
```
Groups (size, correct, outputs) of 12 candidates; 12 failed:

Winning code:
```python
def min_Jumps(steps, d):
  if d % steps == 0:
    return d // steps
  else:
    return (d // steps) + 1
```

## MBPP/622 (train) - a correct candidate exists

Write a function to find the median of two sorted lists of same size.

Implement this Python function:
def get_median(arr1, arr2, n):

Tests:
```python
assert get_median([1, 12, 15, 26, 38], [2, 13, 17, 30, 45], 5) == 16.0
assert get_median([2, 4, 8, 9], [7, 13, 19, 28], 4) == 8.5
assert get_median([3, 6, 14, 23, 36, 42], [2, 18, 27, 39, 49, 55], 6) == 25.0
```
Groups (size, correct, outputs) of 12 candidates; 0 failed:
-  4 bad [12, 5.5, 10]
-  2 bad [17, 8.5, 25]
-  2 OK  [16, 8.5, 25]
-  1 bad [17, 9, 27]
-  1 bad [12, 5.5, 12]

Winning code:
```python
def get_median(arr1, arr2, n):
  merged = list(arr1 + arr2)
  merged.sort()
  mid = n - 1
  if n % 2 == 0:
    return (merged[mid // 2] + merged[mid // 2 + 1]) / 2
  else:
    return merged[mid // 2]
```

## MBPP/626 (train) - NO correct candidate

Write a python function to find the area of the largest triangle that can be inscribed in a semicircle with a given radius.

Implement this Python function:
def triangle_area(r):

Tests:
```python
assert triangle_area(-1) == None
assert triangle_area(0) == 0
assert triangle_area(2) == 4
```
Groups (size, correct, outputs) of 18 candidates; 0 failed:
-  6 bad [0.4330127019, 0, 1.732050808]
-  4 bad [0.5, 0, 2]
-  2 bad [3.141592654, 0, 12.56637061]
-  1 bad [0.3535533906, 0, 1.414213562]
-  1 bad [1.154700538, 0, 4.618802154]

Winning code:
```python
import math

def triangle_area(r):
  area = (math.sqrt(3) / 4) * r * r
  return area
```

## MBPP/630 (train) - NO correct candidate

Write a function to extract all the adjacent coordinates of the given coordinate tuple.

Implement this Python function:
def get_coordinates(test_tup):

Tests:
```python
assert get_coordinates((3, 4)) == [[2, 3], [2, 4], [2, 5], [3, 3], [3, 4], [3, 5], [4, 3], [4, 4], [4, 5]]
assert get_coordinates((4, 5)) ==[[3, 4], [3, 5], [3, 6], [4, 4], [4, 5], [4, 6], [5, 4], [5, 5], [5, 6]]
assert get_coordinates((5, 6)) == [[4, 5], [4, 6], [4, 7], [5, 5], [5, 6], [5, 7], [6, 5], [6, 6], [6, 7]]
```
Groups (size, correct, outputs) of 18 candidates; 1 failed:
-  7 bad [[[4, 4], [2, 4], [3, 5], [3, 3]], [[5, 5], [3, 5], [4, 6], [4, 4]], [[6, 6], [4, 6], [5, 7], [5, 5]]]
-  4 bad [[[2, 3], [2, 4], [2, 5], [3, 3], [3, 5], [4, 3], [4, 4], [4, 5]], [[3, 4], [3, 5], [3, 6], [4, 4], [4, 6], [5, 4], [5, 5], [5, 6]], [[4, 5], [4, 6], [4, 7], [5, 5], [5, 7], [6, 5], [6, 6], [6, 7]]]
-  2 bad [[[2, 4], [4, 4], [3, 3], [3, 5]], [[3, 5], [5, 5], [4, 4], [4, 6]], [[4, 6], [6, 6], [5, 5], [5, 7]]]
-  1 bad [[[2, 4], [4, 4], [3, 3], [3, 5], [2, 3], [2, 5], [4, 3], [4, 5]], [[3, 5], [5, 5], [4, 4], [4, 6], [3, 4], [3, 6], [5, 4], [5, 6]], [[4, 6], [6, 6], [5, 5], [5, 7], [4, 5], [4, 7], [6, 5], [6, 7]]]
-  1 bad [[[2, 3], [2, 4], [3, 3], [3, 5], [4, 4], [4, 5], [4, 3], [3, 5]], [[3, 4], [3, 5], [4, 4], [4, 6], [5, 5], [5, 6], [5, 4], [4, 6]], [[4, 5], [4, 6], [5, 5], [5, 7], [6, 6], [6, 7], [6, 5], [5, 7]]]

Winning code:
```python
def get_coordinates(test_tup):
  x, y = test_tup
  adjacent_coords = [(x+1, y), (x-1, y), (x, y+1), (x, y-1)]
  return adjacent_coords
```

## MBPP/631 (train) - a correct candidate exists

Write a function to replace whitespaces with an underscore and vice versa in a given string.

Implement this Python function:
def replace_spaces(text):

Tests:
```python
assert replace_spaces('Jumanji The Jungle') == 'Jumanji_The_Jungle'
assert replace_spaces('The_Avengers') == 'The Avengers'
assert replace_spaces('Fast and Furious') == 'Fast_and_Furious'
```
Groups (size, correct, outputs) of 18 candidates; 0 failed:
-  9 bad ["Jumanji The Jungle", "The Avengers", "Fast and Furious"]
-  6 OK  ["Jumanji_The_Jungle", "The Avengers", "Fast_and_Furious"]
-  1 bad ["       _   _      ", "            ", "    _   _       "]
-  1 bad ["Jumanji The_Jungle", "The Avengers", "Fast and_Furious"]
-  1 bad ["Jumanji_The_Jungle", "The_Avengers", "Fast_and_Furious"]

Winning code:
```python
def replace_spaces(text):
  return text.replace(' ', '_').replace('_', ' ')
```

## MBPP/640 (train) - NO correct candidate

Write a function to remove the parenthesis and what is inbetween them from a string.

Implement this Python function:
def remove_parenthesis(items):

Tests:
```python
assert remove_parenthesis(["python (chrome)"])==("python")
assert remove_parenthesis(["string(.abc)"])==("string")
assert remove_parenthesis(["alpha(num)"])==("alpha")
```
Groups (size, correct, outputs) of 12 candidates; 11 failed:
-  1 bad [["python "], ["string"], ["alpha"]]

Winning code:
```python
import re

def remove_parenthesis(items):
  clean_items = [re.sub(r'\(.*?\)', '', item) for item in items]
  return clean_items
```

## MBPP/738 (train) - a correct candidate exists

Write a function to calculate the geometric sum of n-1. https://www.w3resource.com/python-exercises/data-structures-and-algorithms/python-recursion-exercise-9.php

Implement this Python function:
def geometric_sum(n):

Tests:
```python
assert geometric_sum(7) == 1.9921875
assert geometric_sum(4) == 1.9375
assert geometric_sum(8) == 1.99609375
```
Groups (size, correct, outputs) of 12 candidates; 0 failed:
-  4 bad [1.984375, 1.875, 1.9921875]
-  3 bad [0.9921875, 0.9375, 0.99609375]
-  3 OK  [1.9921875, 1.9375, 1.99609375]
-  1 bad [0.1666666667, 0.3333333333, 0.1428571429]
-  1 bad [8, 5, 9]

Winning code:
```python
def geometric_sum(n):
  if n < 1:
    return 0
  else:
    return 1/(2**(n-1)) + geometric_sum(n-1)
```

## MBPP/749 (train) - NO correct candidate

Write a function to sort a given list of strings of numbers numerically. https://www.geeksforgeeks.org/python-sort-numeric-strings-in-a-list/

Implement this Python function:
def sort_numeric_strings(nums_str):

Tests:
```python
assert sort_numeric_strings( ['4','12','45','7','0','100','200','-12','-500'])==[-500, -12, 0, 4, 7, 12, 45, 100, 200]
assert sort_numeric_strings(['2','3','8','4','7','9','8','2','6','5','1','6','1','2','3','4','6','9','1','2'])==[1, 1, 1, 2, 2, 2, 2, 3, 3, 4, 4, 5, 6, 6, 6, 7, 8, 8, 9, 9]
assert sort_numeric_strings(['1','3','5','7','1', '3','13', '15', '17','5', '7 ','9','1', '11'])==[1, 1, 1, 3, 3, 5, 5, 7, 7, 9, 11, 13, 15, 17]
```
Groups (size, correct, outputs) of 12 candidates; 0 failed:
- 12 bad [["-500", "-12", "0", "4", "7", "12", "45", "100", "200"], ["1", "1", "1", "2", "2", "2", "2", "3", "3", "4", "4", "5", "6", "6", "6", "7", "8", "8", "9", "9"], ["1", "1", "1", "3", "3", "5", "5", "7", "7 ", "9", "11", "13", "15", "17"]]

Winning code:
```python
def sort_numeric_strings(nums_str):
  sorted_nums = sorted(nums_str, key=int)
  return sorted_nums
```

## MBPP/753 (train) - a correct candidate exists

Write a function to find minimum k records from tuple list. https://www.geeksforgeeks.org/python-find-minimum-k-records-from-tuple-list/ - in this case a verbatim copy of test cases

Implement this Python function:
def min_k(test_list, K):

Tests:
```python
assert min_k([('Manjeet', 10), ('Akshat', 4), ('Akash', 2), ('Nikhil', 8)], 2) == [('Akash', 2), ('Akshat', 4)]
assert min_k([('Sanjeev', 11), ('Angat', 5), ('Akash', 3), ('Nepin', 9)], 3) == [('Akash', 3), ('Angat', 5), ('Nepin', 9)]
assert min_k([('tanmay', 14), ('Amer', 11), ('Ayesha', 9), ('SKD', 16)], 1) == [('Ayesha', 9)]
```
Groups (size, correct, outputs) of 12 candidates; 2 failed:
-  7 bad [[["Akash", 2], ["Akshat", 4]], [["Akash", 3], ["Angat", 5], ["Nepin", 9]], [["Amer", 11]]]
-  3 OK  [[["Akash", 2], ["Akshat", 4]], [["Akash", 3], ["Angat", 5], ["Nepin", 9]], [["Ayesha", 9]]]

Winning code:
```python
def min_k(test_list, K):
  res = sorted(test_list, key=lambda x: x)[:K]
  return res
```

## MBPP/756 (train) - a correct candidate exists

Write a function that matches a string that has an 'a' followed by one or more 'b's. https://www.w3resource.com/python-exercises/re/python-re-exercise-3.php

Implement this Python function:
def text_match_zero_one(text):

Tests:
```python
assert text_match_zero_one("ac")==False
assert text_match_zero_one("dc")==False
assert text_match_zero_one("abbbba")==True
assert text_match_zero_one("dsabbbba")==True
assert text_match_zero_one("asbbbba")==False
assert text_match_zero_one("abaaa")==True
```
Groups (size, correct, outputs) of 12 candidates; 0 failed:
-  5 bad ["Not matched!", "Not matched!", "Found a match!", "Found a match!", "Not matched!", "Found a match!"]
-  3 bad [false, false, true, false, false, true]
-  2 OK  [false, false, true, true, false, true]
-  1 bad ["Not matched!", "Not matched!", "Found a match!", "Not matched!", "Not matched!", "Found a match!"]
-  1 bad [false, false, false, false, false, false]

Winning code:
```python
import re
def text_match_zero_one(text):
  patterns = 'ab+'
  if re.search(patterns, text):
    return 'Found a match!'
  else:
    return 'Not matched!'
```

## MBPP/765 (train) - NO correct candidate

Write a function to find nth polite number. geeksforgeeks.org/n-th-polite-number/

Implement this Python function:
def is_polite(n):

Tests:
```python
assert is_polite(7) == 11
assert is_polite(4) == 7
assert is_polite(9) == 13
```
Groups (size, correct, outputs) of 12 candidates; 3 failed:
-  3 bad [64, 8, 256]
-  2 bad [7, 4, 9]
-  1 bad [false, false, false]
-  1 bad [true, true, false]
-  1 bad [17, 7, 23]

Winning code:
```python
def is_polite(n):
  polite_numbers = []
  i = 1
  while len(polite_numbers) < n:
    if bin(i).count('1') == 1:
      polite_numbers.append(i)
    i += 1
  return polite_numbers[-1]
```

## MBPP/769 (train) - a correct candidate exists

Write a python function to get the difference between two lists.

Implement this Python function:
def Diff(li1, li2):

Tests:
```python
assert (Diff([10, 15, 20, 25, 30, 35, 40], [25, 40, 35])) == [10, 20, 30, 15]
assert (Diff([1,2,3,4,5], [6,7,1])) == [2,3,4,5,6,7]
assert (Diff([1,2,3], [6,7,1])) == [2,3,6,7]
```
Groups (size, correct, outputs) of 12 candidates; 0 failed:
-  6 bad [[10, 20, 30, 15], [2, 3, 4, 5], [2, 3]]
-  2 bad [[10, 15, 20, 30], [2, 3, 4, 5, 6, 7], [2, 3, 6, 7]]
-  2 OK  [[10, 20, 30, 15], [2, 3, 4, 5, 6, 7], [2, 3, 6, 7]]
-  1 bad [[[25, 25], [35, 35], [40, 40]], [[1, 1]], [[1, 1]]]
-  1 bad [[10, 15, 20, 30], [2, 3, 4, 5], [2, 3]]

Winning code:
```python
def Diff(li1,li2):
  diff = list(set(li1) - set(li2))
  return diff
```

## MBPP/773 (train) - NO correct candidate

Write a function to find the occurrence and position of the substrings within a string. Return None if there is no match.

Implement this Python function:
def occurance_substring(text, pattern):

Tests:
```python
assert occurance_substring('python programming, python language','python')==('python', 0, 6)
assert occurance_substring('python programming,programming language','programming')==('programming', 7, 18)
assert occurance_substring('python programming,programming language','language')==('language', 31, 39)
assert occurance_substring('c++ programming, c++ language','python')==None
```
Groups (size, correct, outputs) of 12 candidates; 2 failed:
-  3 bad [[0, 20], [7, 19], [31], null]
-  1 bad [[[0, "python"], [20, "python"]], [[7, "programming"], [19, "programming"]], [[31, "language"]], []]
-  1 bad [[[0, 0], [0, 20]], [[7, 7], [7, 19]], [[31, 31]], []]
-  1 bad [[[1, 0], [2, 1]], [[1, 0], [2, 1]], [[1, 0]], null]
-  1 bad [[["python", 0], ["python", 20]], [["programming", 7], ["programming", 19]], [["language", 31]], null]

Winning code:
```python
def occurance_substring(text, pattern):
    positions = [i for i in range(len(text)) if text.startswith(pattern, i)]
    return positions if positions else None
```

## MBPP/780 (train) - a correct candidate exists

Write a function to find the combinations of sums with tuples in the given tuple list. https://www.geeksforgeeks.org/python-combinations-of-sum-with-tuples-in-tuple-list/

Implement this Python function:
def find_combinations(test_list):

Tests:
```python
assert find_combinations([(2, 4), (6, 7), (5, 1), (6, 10)]) == [(8, 11), (7, 5), (8, 14), (11, 8), (12, 17), (11, 11)]
assert find_combinations([(3, 5), (7, 8), (6, 2), (7, 11)]) == [(10, 13), (9, 7), (10, 16), (13, 10), (14, 19), (13, 13)]
assert find_combinations([(4, 6), (8, 9), (7, 3), (8, 12)]) == [(12, 15), (11, 9), (12, 18), (15, 12), (16, 21), (15, 15)]
```
Groups (size, correct, outputs) of 12 candidates; 5 failed:
-  1 bad [[[6, 13], [6, 6], [6, 16], [13, 6], [13, 16], [6, 16]], [[8, 15], [8, 8], [8, 18], [15, 8], [15, 18], [8, 18]], [[10, 17], [10, 10], [10, 20], [17, 10], [17, 20], [10, 20]]]
-  1 OK  [[[8, 11], [7, 5], [8, 14], [11, 8], [12, 17], [11, 11]], [[10, 13], [9, 7], [10, 16], [13, 10], [14, 19], [13, 13]], [[12, 15], [11, 9], [12, 18], [15, 12], [16, 21], [15, 15]]]
-  1 bad [4, 4, 4]
-  1 bad [[[11, 11], [7, 5], [11, 8], [8, 14], [12, 17], [8, 11]], [[13, 13], [10, 13], [9, 7], [10, 16], [14, 19], [13, 10]], [[15, 15], [12, 15], [15, 12], [11, 9], [12, 18], [16, 21]]]
-  1 bad [[[2, 4], [6, 7], [5, 1], [6, 10], [8, 11], [7, 5], [8, 14], [11, 8], [12, 17], [11, 11], [13, 12], [14, 21], [13, 15], [17, 18], [19, 22]], [[3, 5], [7, 8], [6, 2], [7, 11], [10, 13], [9, 7], [10, 16], [13, 10], [14, 19], [13, 13], [16, 15], [17, 24], [16, 18], [20, 21], [23, 26]], [[4, 6], [8, 9],

Winning code:
```python
from itertools import combinations
def find_combinations(test_list):
  sum_combination = []
  for tuples_combo in combinations(test_list, 2):
    sum_first_comb = sum(tuples_combo[0])
    sum_second_comb = sum(tuples_combo[1])
    sum_combination.append((sum_first_comb, sum_second_comb))
  return sum_combination
```
