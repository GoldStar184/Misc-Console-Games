"""
Misc Console Games

I was going to have this be in various files, but with pyodide it is eaisier for it to be in one file.
"""

from abc import ABC, abstractmethod
from random import randint, choice


class Game(ABC):

    games = {}

    def __init__(self):
        self.done = False
        self.state = self.start
        self.prompt = "> "

    def tab_complete(self, command):
        return []

    def run(self, inp=""):
        return self.state(inp)

    def __init_subclass__(cls, name=None, **kwargs):
        super().__init_subclass__(**kwargs)
        
        if name:
            cls.games[name] = cls


    @abstractmethod
    def start(self, inp):
        pass



class Launcher():
    def __init__(self, games):
        self.games = games
        self.game_names = games.keys()
        self.state = self.setup
        self.game = None

        self.complete_list = None

    def run(self, inp):
        if inp == "\u0003": # I Have Jquery Term send EOS on CTRL+C, So I handle that here.
            if self.game:   
                self.state = self.setup
                self.game = None
                return "Keyboard interrupt received, exiting game.\n" + self.intro()
            else:
                return "Not playing a game, nothing to exit!"
        
        if self.complete_list:
            self.complete_list = None

        return self.state(inp)

    def run_game(self, inp):
        game = self.game
        out = game.run(inp)
        if game.done:
            self.state = self.play_again
            return out + "\nPlay again? (Y/N)"
        return out

    def tab_complete(self, command):
        if self.complete_list:
            possible = self.complete_list
            #rotate the list
            possible.append(possible.pop(0))

            #Return the new value
            return possible[0]

        elif self.state == self.setup:
            possible = [i for i in self.game_names if command in i]

        elif self.state == self.run_game:
            possible = self.game.tab_complete(command)
        else:
            return command

        complete_num = len(possible)

        if complete_num == 0:
            return command
        elif complete_num == 1:
            return possible[0]
        elif complete_num > 1:
            self.complete_list = possible
            return possible[0]
            




    
    def play_again(self, inp):


        inp = inp.lower()
        if len(inp) == 0:
            return "Sorry I did not understand that."

        if inp[0] == "n":
            self.state = self.setup
            self.game = None
            return "\n" + self.intro()

        elif inp[0] == "y":

            # This is very cursed, 
            # I dont know if `self.game = type(self.game)()` would look better or not
            # given that we need to create a new instance of the current game.
            self.game = self.game.__class__()
            self.state = self.run_game
            return self.game.run()

        else:
            return "Sorry I did not understand that."

        

    def intro(self):
        output = "Please type the name of the game you want to play\n"
        output += "Games: " + ", ".join(self.games.keys())
        return output
    
    def setup(self, inp):
        if inp in self.game_names:
            self.game = self.games[inp]()
            self.state = self.run_game
            return self.game.run()
        elif inp == '`':
            # Hide debug game from the game selection menu.
            self.state = self.run_game
            self.game = Debug()
            return self.game.run()

        else:
            return "invallid game!\n" + self.intro()





### --- All games below here --- ###

class Number_Guess(Game, name="Number Guess"):
    
    def start(self, inp):
        self.number = None
        self.min = None
        self.max = None
        self.guesses = 0

        self.state = self.use_default
        return "This is a guess the number game, the default is a number from 1 - 100 (inclusive).\nUse default? (y/n)"

    def use_default(self, inp):
        inp = inp.lower()

        inp = inp.lower()
        if len(inp) == 0:
            return "Sorry I did not understand that."

        if inp[0] == "y":
            self.number = randint(1, 100)

            self.state = self.loop
            return "Using Default.\nPlease Guess a number"
        elif inp[0] == "n":
            self.state = self.custom_min
            return "Whats the minimum number that you want?"
        else:
            return "Sorry I did not understand that."

    def custom_min(self, inp):
        try:
            min = int(inp)
        except ValueError:
            return "I need a number!"
        
        self.min = min
        self.state = self.custom_max
        return "Whats the maximum number that you want?"

    def custom_max(self, inp):
        try:
            max = int(inp)
        except ValueError:
            return "I need a number!"
        if max <= min:
            return "The Max number has to be greater than the Min Number!\nWhats the maximum number that you want?"
        self.max = max
        self.state = self.confirm_custom
        return f"Rage selected: {self.min} - {self.max} (inclusive).\n Is this correct? (y/n)"

    def confirm_custom(self, inp):
        inp = inp.lower()

        inp = inp.lower()
        if len(inp) == 0:
            return "Sorry I did not understand that."

        if inp[0] == "y":
            self.number = randint(self.min, self.max)
            self.state = self.loop
            return "Please Guess a number"
        elif inp[0] == "n":
            self.state = self.custom_min
            return "Whats the minimum number that you want?"
        else:
            return "Sorry I did not understand that."


    def loop(self, inp):
        try:
            n = int(inp)
        except ValueError:
            return "I need a number!"
        self.guesses += 1
        if n == self.number:
            self.done = True
            return f"Correct!\nIt took {self.guesses} guesses!"
        elif self.number > n:
            return "The Number is bigger than that"
        elif self.number < n:
            return "The Number is smaller than that"

class Rock_Paper_Scissors(Game, name="Rock Paper Scissors"):
    def start(self, inp):
        out = "This is (R)ock (P)aper (S)cissors\n"
        self.comp_choice = choice(["Rock", "Paper", "Scissors"])
        out += "Please Make a choice by giving the first letter of your object."
        self.state = self.loop
        return out

    def loop(self, inp):
        inp = inp.strip().upper()

        # First: input validity checks
        if len(inp) != 1 or inp not in "RPS":
            return "INVALID INPUT!"
        
        out = f"The Computer Chose {self.comp_choice}..\n"

        comp = self.comp_choice[0] # Get the first letter
        self.done = True
        #Now we find out who wins
        if inp == comp:
            return out + "ITS A TIE!"
        if (inp == "R" and comp == "S") or (inp == "P" and comp == "R") or (inp == "S" and comp == "P"):
            return out + "YOU WIN!"
        else:
            return out + "you loose..."

class Debug(Game):
    def start(self, inp):
        out = "This is a debug game \n type 'exit' to exit"
        self.state = self.loop
        return out
    
    def loop(self, inp):
        if inp == "exit":
            self.done = True
        return repr(inp)
