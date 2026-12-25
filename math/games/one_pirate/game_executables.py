from game_calculations import GameCalculations
from collections import Counter
from math import prod
from src.calculations.ways import Ways


class GameExecutables(GameCalculations):

    def evaluate_ways_board(self):
        self.win_data = Ways.get_ways_data(self.config, self.board)
        for win in self.win_data['wins']:
            # The SDK folds wild multipliers into its ways count. Report physical ways separately.
            counts = Counter(pos['reel'] for pos in win['positions'])
            ways = prod(counts.values())
            win['meta'] = {
                'ways': ways,
                'winWithoutMult': round(ways * self.config.paytable[win['kind'], win['symbol']], 2),
                'globalMult': 1,
            }
            self.record({'kind': win['kind'], 'symbol': win['symbol'], 'ways': ways, 'gametype': self.gametype})
        self.win_manager.update_spinwin(self.win_data["totalWin"])
        Ways.emit_wayswin_events(self)
