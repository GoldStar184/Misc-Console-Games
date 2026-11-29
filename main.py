"""
Misc Console Games

I was going to have this be in various files, but with pyodide it is eaisier for it to be in one file.
"""

from abc import ABC, abstractmethod

class Game(ABC):

    games = {}

    def __init__(self):
        self.done = False
        self.state = self.start
        self.prompt = "> "

    def run(self, inp=""):
        return self.state(inp)

    def __init_subclass__(cls, name=None, **kwargs):
        super().__init_subclass__(**kwargs)
        
        if name:
            cls.games[name] = cls


    @abstractmethod
    def start(self, inp):
        pass

    def done(self, inp):
        return "Fallback, this program is done!"


class Launcher():
    def __init__(self, games):
        self.games = games
        self.state = self.setup
        self.game = None

    def run(self, inp):
        return self.state(inp)

    def run_game(self, inp):
        game = self.game
        out = game.run(inp)
        if game.done:
            self.state = self.setup
            out += "\n" + self.intro()
        return out
    
    def intro(self):
        output = "Please type the name of the game you want to play\n"
        output += "Games: " + ", ".join(self.games.keys())
        return output
    
    def setup(self, inp):
        if inp in self.games.keys():
            self.game = self.games[inp]()
            self.state = self.run_game
            return self.game.run()
        else:
            return "invallid game!\n" + self.intro()





### --- All games below here --- ###

class Number_Guess(Game, name="Number Guess"):
    
    def start(self, inp):
        from random import randint
        self.number = randint(1, 100)

        self.state = self.loop
        
        return "This is a guess the number game, the default is a number from 1 - 100.\nPlease guess a number"

    def loop(self, inp):
        try:
            n = int(inp)
        except ValueError:
            return "I need a number!"
        if n == self.number:
            self.done = True
            return "Correct!"
        if self.number > n:
            return "The Number is bigger than that"
        if self.number < n:
            return "The Number is smaller than that"