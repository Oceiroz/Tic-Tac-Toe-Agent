from cmath import inf
from typing import override

from co2114.optimisation.adversarial import (
    State,
    Numeric,
    AdversarialAgent,
    Tile,
    Board
)
    

class AssignmentAgent02(AdversarialAgent):
    """ An agent that plays an adversarial game.
    Has the following methods:
        `to_move`: Determine whose turn it is in a given state, returns "player", "opponent", or "terminal".
        `moves`: Generate all possible moves from a given state.
        `score`: Evaluate the score of a terminal state.
    """
    @override
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.prev_boards = {}

    def board_to_dict(self, state:State) -> tuple:
        return tuple(tuple(tile.player for tile in row) for row in state)


    @override
    def moves(self, state:Board) -> list[Board]:
        """ Moves available from the given Tic-Tac-Toe state.
            :param state: The current game state as a list of lists representing the board and possible moves
            :return: A list of possible resulting game states with a legal moves.
        """
        to_move = self.to_move(state)

        if self.player == "X":
            player = "X" if to_move == "player" else "O"
        else:
            player = "X" if to_move == "opponent" else "O"

        possible_moves = []
        for i in range(3):
            for j in range(3):
                if state[i][j].player is None:
                    move = [row[:] for row in state]
                    move[i][j] = Tile(player)
                    possible_moves.append(move)
        return possible_moves

    def utility(self, action: tuple[str, State]) -> Numeric:
        """ Utility of a given action for the agent.
        
        :param action: Action tuple of ("move", State).
        :return: utility of action
        """
        command, state = action
        return self.score(state)

    @override
    def program(self, percepts:State) -> tuple[str, State]:
        """ The agent's program.
        
        It should determine the best move given the current state of the game, and select an action accordingly.
        
        :param percepts: Current state of the game
        :return action: The action to be performed by the agent. Should be a tuple of ("move", state).
        """
        max_utility = -inf
        best_move = None

        potential_moves = self.moves(percepts)
        for move in potential_moves:
            utility_value = self.get_smallest(move, -inf, inf)
            if utility_value > max_utility:
                max_utility = utility_value
                best_move = move

        return "move", best_move

    def get_biggest(self, state:State, a:float, b:float) -> Numeric:
        board = self.board_to_dict(state)
        if board in self.prev_boards:
            return self.prev_boards[board]

        score = self.to_move(state)
        if score == "terminal":
            return self.utility(("move", state))

        value = -inf
        for option in self.moves(state):
            value = max(value, self.get_smallest(option, a, b))
            if value >= b:
                self.prev_boards[board] = value
                return value
            a = max(a, value)

        self.prev_boards[board] = value
        return value

    def get_smallest(self, state:State, a:float, b:float) -> Numeric:
        board = self.board_to_dict(state)
        if board in self.prev_boards:
            return self.prev_boards[board]

        score = self.to_move(state)
        if score == "terminal":
            return self.utility(("move", state))
        value = inf
        for option in self.moves(state):
            value = min(value, self.get_biggest(option, a, b))
            if value <= a:
                self.prev_boards[board] = value
                return value
            b = min(b, value)


        self.prev_boards[board] = value
        return value

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser()
    parser.add_argument("--play",
                        action="store_true",
                        help="Play a game against the agent.")
    args = parser.parse_args()
    
    if args.play:
        """ Interactive game to play against agent. """
        from co2114.optimisation.adversarial import (
            TicTacToeAgent,
            InteractiveTicTacToeGame
        )
        
        environment = InteractiveTicTacToeGame()
        
        class AgentPlayer(AssignmentAgent02, TicTacToeAgent):
            """ TicTacToe agent based on AssignmentAgent02 """
            pass
        
        agent = AgentPlayer()
        
        environment.add_agent(agent, player="O")
        environment.run()
    else:
        def sanity_check():
            """ Simple sanity check for the AssignmentAgent02 class. """
            agent = AssignmentAgent02()
            print("Sanity check passed.")

        sanity_check()