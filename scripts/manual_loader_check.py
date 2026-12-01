# test_loader.py
from data.vocab_loader import load_word

# First call - should fetch from API
print("--- First Call ---")
result = load_word('water', 'Hindi', 'Days and Objects')
print(result)

# Second call - should load from cache
print("--- Second Call ---")
result = load_word('water', 'Hindi', 'Days and Objects')
print(result)