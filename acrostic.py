import random
import re
import argparse

from textual.app import App
from textual.widgets import Footer, Header, Input, ListView, ListItem, Button, Label
from textual.containers import HorizontalGroup, VerticalGroup

from unidecode import unidecode

dict_fr = "francais.txt"

parser = argparse.ArgumentParser(prog='Acrostic generator', description='Generate acrostics from citations.')
parser.add_argument('-c', '--citation', type=str, nargs='?', help='input citation text')
parser.add_argument('-s', '--source', type=str, nargs='?', help='input source text')
parser.add_argument('-d', '--dict', type=str, nargs='?', help='input dictionary file', default=dict_fr)

args = parser.parse_args()

dictionnary_file = args.dict
citation_input = args.citation
source_input = args.source

def clean_input(text):
    return re.sub(r'[^\w]', '', unidecode(text.lower()))

def check_citation(text, source):
    """
    Check if the given citation contains the specified source.
    """
    citation_chars = list(text)
    source_chars = list(source)
    for char in source_chars:
        if char in citation_chars:
            citation_chars.remove(char)
        else:
            return False
    return True

if not check_citation(clean_input(citation_input), clean_input(source_input)):
    print(citation_input, source_input)
    print("The citation does not contain all letters of the source.")
    exit(1)

class AnagramList(VerticalGroup):
    def __init__(self, anagrams, position=0, id=None):
        super().__init__(id=id)
        self.position = position
        self.anagrams = anagrams

    def on_button_pressed(self, event: Button.Pressed):
        self.app.locked[self.position] = ""
        self.app.update_views()

    def update_list(self):
        if self.app.locked[self.position] == "":
            self.query_one(Button).label = "-"
        else:
            self.query_one(Button).label = "X"
        for item in self.anagrams:
            label = Label(item)
            label.data = item.lower()
            self.query_one(Anagrams).append(ListItem(label))

    def compose(self):
        yield Button("-", compact=True, variant="error")
        yield Label(f"{str(len(self.anagrams))}")
        yield Anagrams(self.anagrams, position=self.position)

class Anagrams(ListView):
    def __init__(self, anagrams, position=0, id=None):
        super().__init__(id=id)
        self.anagrams = anagrams
        self.position = position

    def on_list_view_selected(self, event: ListView.Selected):
        self.highlighted_child.children[0].data
        self.app.locked[self.position] = self.highlighted_child.children[0].data
        self.app.update_views()

class Acrostic(App):
    ENABLE_COMMAND_PALETTE = False
    BINDINGS = []

    def __init__(self):
        super().__init__()
        self.locked = []
        self.anagrams = []
        self.source_input = ""
        self.citation_input = ""
    
    def compose(self):
        l = ["apple", "angle", "amble"]
        yield Header()
        yield Input(placeholder="Citation", id="citation_input", value=citation_input)
        yield Input(placeholder="Source", id="source_input", value=source_input)
        with HorizontalGroup():
            yield Button("Find Anagrams", id="find_button", compact=True)
            yield Label(id="info_label")
            yield Button("Back", id="back_button", compact=True)
        # yield Label("", id="message")
        yield HorizontalGroup(id="anagrams")
        # yield Label(self.status_message(), id="status")
        yield Footer()

    def on_button_pressed(self, event: Button.Pressed):
        if event.button.id == "find_button":
            self.citation_input = clean_input(self.query_one("#citation_input").value)
            self.source_input = clean_input(self.query_one("#source_input").value)
            if not check_citation(self.citation_input, self.source_input):
                return
            self.citation_input = sorted(list(self.citation_input))
            self.source_input = list(self.source_input)
            self.locked = [""]*len(self.source_input)
            self.update_views()
        elif event.button.id == "back_button":
            for i in range(len(self.locked)-1, -1, -1):
                if self.locked[i] != "":
                    self.locked[i] = ""
                    break
            self.update_views()
    
    def update_views(self):
        citation_current = self.citation_input.copy()
        for lock in self.locked:
            for char in lock[1:]:
                citation_current.remove(char)

        for widget in self.query_one("#anagrams").children:
            widget.remove()

        for i, lock in enumerate(self.locked):
            if lock == "":
                list_anagrams = None
                citation_reduced = citation_current.copy()
                for j, char in enumerate(self.source_input):
                    if i != j:
                        citation_reduced.remove(char)
                list_anagrams = AnagramList(list_anagrams_simple(citation_reduced, self.source_input[i]), position=i)
                self.query_one("#anagrams").mount(list_anagrams)
                list_anagrams.update_list()
            else:
                list_anagrams = AnagramList([lock], position=i)
                self.query_one("#anagrams").mount(list_anagrams)
                list_anagrams.update_list()
        remaining_letters = len([x for x in self.locked if x == ""])
        if remaining_letters == 0:
            remaining_letters = 1
        
        for lock in self.locked:
            if lock != "":
                citation_current.remove(lock[0])

        self.query_one("#info_label").update(f"remaining: {"".join(citation_current)}, {len(citation_current)} letters, {len(citation_current)/remaining_letters:.2f} ratio")

def contains_word(citation_chars, word):
    """
    Check if the given citation contains all characters of the specified word.
    """
    citation_chars_mod = citation_chars.copy()
    for char in word:
        try:
            citation_chars_mod.remove(char)
        except ValueError:
            return False, citation_chars
    return True, citation_chars_mod

def list_anagrams_simple(citation, letter, length=0):
    anagrams = []
    with open(dictionnary_file, 'r', encoding='utf-8') as f:
        words = f.read().splitlines()
        for word in words:
            if length > 0 and len(word) != length:
                continue
            if word.lower()[0] == letter:
                found, _ = contains_word(citation, word)
                if found:
                    anagrams.append(word.capitalize())
    anagrams.sort(key=lambda x: -len(x))
    return anagrams

# find_anagram("La science n'a pas de patrie, parce que le savoir est le patrimoine de l'humanite, le flambeau qui eclaire le monde.", "Louis Pasteur")
# find_anagram("Les premiers principes ne peuvent etre connus que par intuition ; et au contraire, les consequences eloignees ne peuvent l’etre que par deduction", "Rene Descartes")

if __name__ == "__main__":
    app = Acrostic()
    app.run()