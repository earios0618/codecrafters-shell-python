class TrieNode:
    def __init__(self, ch):
        self.children = {}
        self.ch = ch
        self.isWord = False

    def get_words(self, prefix, words):
        if (self.isWord):
            words.append(prefix)
        for child in self.children.values():
            child.get_words(prefix + child.ch, words)

class Trie:
    def __init__(self):
        self.root = TrieNode(None)

    def insert(self, word):
        curr = self.root
        for ch in word:
            child = curr.children.get(ch)
            if (child is None):
                child = TrieNode(ch)
                curr.children[ch] = child
            curr = child
        curr.isWord = True

    def starts_with(self, prefix):
        curr = self.root
        words = []
        for ch in prefix:
            child = curr.children.get(ch)
            if (child is None):
                return words
            curr = child
        curr.get_words(prefix, words)
        return words
