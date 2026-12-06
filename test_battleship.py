import unittest
from battleship import BattleshipGame


class TestBattleshipGame(unittest.TestCase):
    def setUp(self) -> None:
        self.game = BattleshipGame(size=10)

    def test_parse_row_valid_and_invalid(self) -> None:
        self.assertEqual(self.game.parse_row("A"), 0)
        self.assertEqual(self.game.parse_row("b"), 1)
        self.assertEqual(self.game.parse_row(" 9 "), 9)
        self.assertIsNone(self.game.parse_row("Z"))
        self.assertIsNone(self.game.parse_row("10"))
        self.assertIsNone(self.game.parse_row(""))

    def test_can_place_ship_boundaries_and_buffer(self) -> None:
        # Допустиме розміщення біля лівого верхнього краю
        self.assertTrue(self.game.can_place_ship(self.game.player_board, 0, 0, 4, True))
        # Вихід за праву межу (стовпчики 8, 9, 10, 11)
        self.assertFalse(self.game.can_place_ship(self.game.player_board, 0, 8, 4, True))
        # Вихід за нижню межу (рядки 8, 9, 10 -> nr = 10 >= 10)
        self.assertFalse(self.game.can_place_ship(self.game.player_board, 8, 4, 3, False))

        # Розміщуємо корабель A0..A3 та перевіряємо кутовий дотик у B4
        for c in range(4):
            self.game.player_board[0][c] = 'S'
        self.assertFalse(self.game.can_place_ship(self.game.player_board, 1, 4, 2, True))
        # Через 1 клітинку (рядок C, індекс 2) розміщення дозволено
        self.assertTrue(self.game.can_place_ship(self.game.player_board, 2, 0, 2, True))

    def test_get_ship_coordinates_and_is_ship_sunk(self) -> None:
        # Горизонтальний трипалубний корабель у рядку D (індекс 3), стовпчики 2..4
        self.game.bot_board[3][2] = 'X'
        self.game.bot_board[3][3] = 'X'
        self.game.bot_board[3][4] = 'S'

        coords = self.game.get_ship_coordinates(self.game.bot_board, 3, 2)
        self.assertEqual(set(coords), {(3, 2), (3, 3), (3, 4)})
        self.assertFalse(self.game.is_ship_sunk(self.game.bot_board, coords))

        # Добиваємо останню палубу
        self.game.bot_board[3][4] = 'X'
        self.assertTrue(self.game.is_ship_sunk(self.game.bot_board, coords))


if __name__ == "__main__":
    unittest.main()
