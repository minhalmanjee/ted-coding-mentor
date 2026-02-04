"""
LeetCode Problems Database
Contains 10 problems with test cases
"""

PROBLEMS = [
    {
        "id": 1,
        "title": "Two Sum",
        "difficulty": "Easy",
        "description": """Given an array of integers nums and an integer target,
return indices of the two numbers such that they add up to target.

You may assume that each input would have exactly one solution,
and you may not use the same element twice.

You can return the answer in any order.""",
        "examples": [
            {"input": {"nums": [2,7,11,15], "target": 9}, "output": [0,1], "explanation": "Because nums[0] + nums[1] == 9, we return [0, 1]."},
            {"input": {"nums": [3,2,4], "target": 6}, "output": [1,2]},
            {"input": {"nums": [3,3], "target": 6}, "output": [0,1]}
        ],
        "function_name": "twoSum",
        "function_signature": "def twoSum(nums, target):",
        "test_cases": [
            {"nums": [2,7,11,15], "target": 9, "expected": [0,1]},
            {"nums": [3,2,4], "target": 6, "expected": [1,2]},
            {"nums": [3,3], "target": 6, "expected": [0,1]},
            {"nums": [1,5,3,7,2], "target": 9, "expected": [3,4]},
            {"nums": [-1,-2,-3,-4,-5], "target": -8, "expected": [2,4]},
        ],
        "starter_code": """def twoSum(nums, target):
    # Your code here
    pass""",
        "starter_code_by_language": {
            "python": """def twoSum(nums, target):
    # Your code here
    pass""",
            "cpp": """class Solution {
public:
    vector<int> twoSum(vector<int>& nums, int target) {
        // Your code here
        
    }
};""",
            "java": """class Solution {
    public int[] twoSum(int[] nums, int target) {
        // Your code here
        
    }
}"""
        }
    },
    {
        "id": 2,
        "title": "Valid Palindrome",
        "difficulty": "Easy",
        "description": """A phrase is a palindrome if, after converting all uppercase letters into lowercase letters and removing all non-alphanumeric characters, it reads the same forward and backward.

Given a string s, return true if it is a palindrome, or false otherwise.""",
        "examples": [
            {"input": {"s": "A man, a plan, a canal: Panama"}, "output": True, "explanation": "amanaplanacanalpanama is a palindrome."},
            {"input": {"s": "race a car"}, "output": False, "explanation": "raceacar is not a palindrome."},
            {"input": {"s": " "}, "output": True, "explanation": "s is an empty string \"\" after removing non-alphanumeric characters."}
        ],
        "function_name": "isPalindrome",
        "function_signature": "def isPalindrome(s):",
        "test_cases": [
            {"s": "A man, a plan, a canal: Panama", "expected": True},
            {"s": "race a car", "expected": False},
            {"s": " ", "expected": True},
            {"s": "Madam", "expected": True},
            {"s": "No 'x' in Nixon", "expected": True},
        ],
        "starter_code": """def isPalindrome(s):
    # Your code here
    pass""",
        "starter_code_by_language": {
            "python": """def isPalindrome(s):
    # Your code here
    pass""",
            "cpp": """class Solution {
public:
    bool isPalindrome(string s) {
        // Your code here
        
    }
};""",
            "java": """class Solution {
    public boolean isPalindrome(String s) {
        // Your code here
        
    }
}"""
        }
    },
    {
        "id": 3,
        "title": "Best Time to Buy and Sell Stock",
        "difficulty": "Easy",
        "description": """You are given an array prices where prices[i] is the price of a given stock on the ith day.

You want to maximize your profit by choosing a single day to buy one stock and choosing a different day in the future to sell that stock.

Return the maximum profit you can achieve from this transaction. If you cannot achieve any profit, return 0.""",
        "examples": [
            {"input": {"prices": [7,1,5,3,6,4]}, "output": 5, "explanation": "Buy on day 2 (price = 1) and sell on day 5 (price = 6), profit = 6-1 = 5."},
            {"input": {"prices": [7,6,4,3,1]}, "output": 0, "explanation": "In this case, no transactions are done and the max profit = 0."}
        ],
        "function_name": "maxProfit",
        "function_signature": "def maxProfit(prices):",
        "test_cases": [
            {"prices": [7,1,5,3,6,4], "expected": 5},
            {"prices": [7,6,4,3,1], "expected": 0},
            {"prices": [1,2], "expected": 1},
            {"prices": [2,4,1], "expected": 2},
            {"prices": [3,2,6,5,0,3], "expected": 4},
        ],
        "starter_code": """def maxProfit(prices):
    # Your code here
    pass""",
        "starter_code_by_language": {
            "python": """def maxProfit(prices):
    # Your code here
    pass""",
            "cpp": """class Solution {
public:
    int maxProfit(vector<int>& prices) {
        // Your code here
        
    }
};""",
            "java": """class Solution {
    public int maxProfit(int[] prices) {
        // Your code here
        
    }
}"""
        }
    },
    {
        "id": 4,
        "title": "Contains Duplicate",
        "difficulty": "Easy",
        "description": """Given an integer array nums, return true if any value appears at least twice in the array, and return false if every element is distinct.""",
        "examples": [
            {"input": {"nums": [1,2,3,1]}, "output": True},
            {"input": {"nums": [1,2,3,4]}, "output": False},
            {"input": {"nums": [1,1,1,3,3,4,3,2,4,2]}, "output": True}
        ],
        "function_name": "containsDuplicate",
        "function_signature": "def containsDuplicate(nums):",
        "test_cases": [
            {"nums": [1,2,3,1], "expected": True},
            {"nums": [1,2,3,4], "expected": False},
            {"nums": [1,1,1,3,3,4,3,2,4,2], "expected": True},
            {"nums": [1], "expected": False},
            {"nums": [1,2,3,4,5,6,7,8,9,10], "expected": False},
        ],
        "starter_code": """def containsDuplicate(nums):
    # Your code here
    pass""",
        "starter_code_by_language": {
            "python": """def containsDuplicate(nums):
    # Your code here
    pass""",
            "cpp": """class Solution {
public:
    bool containsDuplicate(vector<int>& nums) {
        // Your code here
        
    }
};""",
            "java": """class Solution {
    public boolean containsDuplicate(int[] nums) {
        // Your code here
        
    }
}"""
        }
    },
    {
        "id": 5,
        "title": "Reverse Linked List",
        "difficulty": "Easy",
        "description": """Given the head of a singly linked list, reverse the list, and return the reversed list.""",
        "examples": [
            {"input": {"head": [1,2,3,4,5]}, "output": [5,4,3,2,1]},
            {"input": {"head": [1,2]}, "output": [2,1]},
            {"input": {"head": []}, "output": []}
        ],
        "function_name": "reverseList",
        "function_signature": "def reverseList(head):",
        "test_cases": [
            {"head": [1,2,3,4,5], "expected": [5,4,3,2,1]},
            {"head": [1,2], "expected": [2,1]},
            {"head": [], "expected": []},
            {"head": [1], "expected": [1]},
        ],
        "starter_code": """# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next
def reverseList(head):
    # Your code here
    pass""",
        "starter_code_by_language": {
            "python": """# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next
def reverseList(head):
    # Your code here
    pass""",
            "cpp": """/**
 * Definition for singly-linked list.
 * struct ListNode {
 *     int val;
 *     ListNode *next;
 *     ListNode() : val(0), next(nullptr) {}
 *     ListNode(int x) : val(x), next(nullptr) {}
 *     ListNode(int x, ListNode *next) : val(x), next(next) {}
 * };
 */
class Solution {
public:
    ListNode* reverseList(ListNode* head) {
        // Your code here
        
    }
};""",
            "java": """/**
 * Definition for singly-linked list.
 * public class ListNode {
 *     int val;
 *     ListNode next;
 *     ListNode() {}
 *     ListNode(int val) { this.val = val; }
 *     ListNode(int val, ListNode next) { this.val = val; this.next = next; }
 * }
 */
class Solution {
    public ListNode reverseList(ListNode head) {
        // Your code here
        
    }
}"""
        }
    },
    {
        "id": 6,
        "title": "Maximum Subarray",
        "difficulty": "Medium",
        "description": """Given an integer array nums, find the contiguous subarray (containing at least one number) which has the largest sum and return its sum.

A subarray is a contiguous part of an array.""",
        "examples": [
            {"input": {"nums": [-2,1,-3,4,-1,2,1,-5,4]}, "output": 6, "explanation": "[4,-1,2,1] has the largest sum = 6."},
            {"input": {"nums": [1]}, "output": 1},
            {"input": {"nums": [5,4,-1,7,8]}, "output": 23}
        ],
        "function_name": "maxSubArray",
        "function_signature": "def maxSubArray(nums):",
        "test_cases": [
            {"nums": [-2,1,-3,4,-1,2,1,-5,4], "expected": 6},
            {"nums": [1], "expected": 1},
            {"nums": [5,4,-1,7,8], "expected": 23},
            {"nums": [-1], "expected": -1},
            {"nums": [-2,-1], "expected": -1},
        ],
        "starter_code": """def maxSubArray(nums):
    # Your code here
    pass""",
        "starter_code_by_language": {
            "python": """def maxSubArray(nums):
    # Your code here
    pass""",
            "cpp": """class Solution {
public:
    int maxSubArray(vector<int>& nums) {
        // Your code here
        
    }
};""",
            "java": """class Solution {
    public int maxSubArray(int[] nums) {
        // Your code here
        
    }
}"""
        }
    },
    {
        "id": 7,
        "title": "Climbing Stairs",
        "difficulty": "Easy",
        "description": """You are climbing a staircase. It takes n steps to reach the top.

Each time you can either climb 1 or 2 steps. In how many distinct ways can you climb to the top?""",
        "examples": [
            {"input": {"n": 2}, "output": 2, "explanation": "There are two ways to climb to the top. 1. 1 step + 1 step 2. 2 steps"},
            {"input": {"n": 3}, "output": 3, "explanation": "There are three ways to climb to the top. 1. 1 step + 1 step + 1 step 2. 1 step + 2 steps 3. 2 steps + 1 step"}
        ],
        "function_name": "climbStairs",
        "function_signature": "def climbStairs(n):",
        "test_cases": [
            {"n": 2, "expected": 2},
            {"n": 3, "expected": 3},
            {"n": 1, "expected": 1},
            {"n": 4, "expected": 5},
            {"n": 5, "expected": 8},
        ],
        "starter_code": """def climbStairs(n):
    # Your code here
    pass""",
        "starter_code_by_language": {
            "python": """def climbStairs(n):
    # Your code here
    pass""",
            "cpp": """class Solution {
public:
    int climbStairs(int n) {
        // Your code here
        
    }
};""",
            "java": """class Solution {
    public int climbStairs(int n) {
        // Your code here
        
    }
}"""
        }
    },
    {
        "id": 8,
        "title": "Valid Anagram",
        "difficulty": "Easy",
        "description": """Given two strings s and t, return true if t is an anagram of s, and false otherwise.

An Anagram is a word or phrase formed by rearranging the letters of a different word or phrase, typically using all the original letters exactly once.""",
        "examples": [
            {"input": {"s": "anagram", "t": "nagaram"}, "output": True},
            {"input": {"s": "rat", "t": "car"}, "output": False}
        ],
        "function_name": "isAnagram",
        "function_signature": "def isAnagram(s, t):",
        "test_cases": [
            {"s": "anagram", "t": "nagaram", "expected": True},
            {"s": "rat", "t": "car", "expected": False},
            {"s": "listen", "t": "silent", "expected": True},
            {"s": "a", "t": "a", "expected": True},
            {"s": "ab", "t": "ba", "expected": True},
        ],
        "starter_code": """def isAnagram(s, t):
    # Your code here
    pass""",
        "starter_code_by_language": {
            "python": """def isAnagram(s, t):
    # Your code here
    pass""",
            "cpp": """class Solution {
public:
    bool isAnagram(string s, string t) {
        // Your code here
        
    }
};""",
            "java": """class Solution {
    public boolean isAnagram(String s, String t) {
        // Your code here
        
    }
}"""
        }
    },
    {
        "id": 9,
        "title": "Group Anagrams",
        "difficulty": "Medium",
        "description": """Given an array of strings strs, group the anagrams together. You can return the answer in any order.

An Anagram is a word or phrase formed by rearranging the letters of a different word or phrase, typically using all the original letters exactly once.""",
        "examples": [
            {"input": {"strs": ["eat","tea","tan","ate","nat","bat"]}, "output": [["bat"],["nat","tan"],["ate","eat","tea"]]},
            {"input": {"strs": [""]}, "output": [[""]]},
            {"input": {"strs": ["a"]}, "output": [["a"]]}
        ],
        "function_name": "groupAnagrams",
        "function_signature": "def groupAnagrams(strs):",
        "test_cases": [
            {"strs": ["eat","tea","tan","ate","nat","bat"], "expected": [["bat"],["nat","tan"],["ate","eat","tea"]]},
            {"strs": [""], "expected": [[""]]},
            {"strs": ["a"], "expected": [["a"]]},
        ],
        "starter_code": """def groupAnagrams(strs):
    # Your code here
    pass""",
        "starter_code_by_language": {
            "python": """def groupAnagrams(strs):
    # Your code here
    pass""",
            "cpp": """class Solution {
public:
    vector<vector<string>> groupAnagrams(vector<string>& strs) {
        // Your code here
        
    }
};""",
            "java": """class Solution {
    public List<List<String>> groupAnagrams(String[] strs) {
        // Your code here
        
    }
}"""
        }
    },
    {
        "id": 10,
        "title": "Longest Common Prefix",
        "difficulty": "Easy",
        "description": """Write a function to find the longest common prefix string amongst an array of strings.

If there is no common prefix, return an empty string "".""",
        "examples": [
            {"input": {"strs": ["flower","flow","flight"]}, "output": "fl"},
            {"input": {"strs": ["dog","racecar","car"]}, "output": "", "explanation": "There is no common prefix among the input strings."}
        ],
        "function_name": "longestCommonPrefix",
        "function_signature": "def longestCommonPrefix(strs):",
        "test_cases": [
            {"strs": ["flower","flow","flight"], "expected": "fl"},
            {"strs": ["dog","racecar","car"], "expected": ""},
            {"strs": ["ab", "a"], "expected": "a"},
            {"strs": ["", ""], "expected": ""},
            {"strs": ["a"], "expected": "a"},
        ],
        "starter_code": """def longestCommonPrefix(strs):
    # Your code here
    pass""",
        "starter_code_by_language": {
            "python": """def longestCommonPrefix(strs):
    # Your code here
    pass""",
            "cpp": """class Solution {
public:
    string longestCommonPrefix(vector<string>& strs) {
        // Your code here
        
    }
};""",
            "java": """class Solution {
    public String longestCommonPrefix(String[] strs) {
        // Your code here
        
    }
}"""
        }
    },
]

def get_random_problem():
    import random
    return random.choice(PROBLEMS)

def get_problem_by_id(problem_id):
    for problem in PROBLEMS:
        if problem["id"] == problem_id:
            return problem
    return None

def format_problem_for_editor(problem, language="python"):
    """
    Format problem for editor with language-specific boilerplate.
    language: "python", "cpp", or "java"
    """
    examples_text = ""
    for i, example in enumerate(problem["examples"], 1):
        examples_text += f"\nExample {i}:\n"
        examples_text += f"Input: {example['input']}\n"
        examples_text += f"Output: {example['output']}\n"
        if 'explanation' in example:
            examples_text += f"Explanation: {example['explanation']}\n"

    # Get starter code for the selected language
    if "starter_code_by_language" in problem and language in problem["starter_code_by_language"]:
        starter_code = problem["starter_code_by_language"][language]
    else:
        # Fallback to Python starter_code
        starter_code = problem.get("starter_code", "")

    # Format comment block based on language
    if language == "python":
        comment_start = '"""'
        comment_end = '"""'
    else:  # C++ or Java
        comment_start = '/*'
        comment_end = '*/'

    return f'''{comment_start}
LeetCode Problem: {problem['title']}
Difficulty: {problem['difficulty']}

{problem['description']}
{examples_text}
{comment_end}

{starter_code}
'''
