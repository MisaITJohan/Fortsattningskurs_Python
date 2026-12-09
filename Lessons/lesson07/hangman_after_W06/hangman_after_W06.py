# Denna vecka uppdaterar vi .load_words_from_file() till att använda pathlib
# samt skapar en placeholder för en mer visuell upplevelse när man spelar.
from pathlib import Path
import random

# Vi samlar våra konstanter här för att göra det lättare att konfigurera.
DEFAULT_MAX_INCORRECT_GUESSES: int = 5


# Model-klassen hanterar spelets data och logik.
class HangmanModel:
    """En klass som hanterar spellogiken samt lagrar information om spelstatus."""

    def __init__(self,
                 max_incorrect_guesses: int = DEFAULT_MAX_INCORRECT_GUESSES,
    ) -> None:
        self.possible_words: list[str] | None = None
        self.max_incorrect_guesses: int = max_incorrect_guesses
        self.secret_word: str = ""
        self.guessed_letters: set[str] = set()
        self.current_guess: str = ""
        self.custom_list_path: str = ""
        # Vi väntar med att starta omgången tills controllern anropar setup().
        self._setup(start_game=False)

    def _setup(self, start_game: bool = True) -> None:
        self.game_is_finished: bool = False
        self.incorrect_guesses_count: int = 0
        if start_game:
            self.get_word_to_guess()
            if len(self.guessed_letters) > 0:
                self.guessed_letters.clear()

    def setup(self) -> None:
        self._setup()

    def load_words_from_file(self, target_path: str | None = None):
        if target_path is None and not self.custom_list_path:
            target_path = Path("wordlist_creator/wordlist.txt")
        elif self.custom_list_path:
            target_path = self.custom_list_path
        elif target_path:
            self.custom_list_path = target_path

        file_to_check = Path(target_path)

        if not file_to_check.exists():
            if not self.custom_list_path:
                file_to_open = Path("wordlist.txt")
            else:
                file_to_open = Path(self.custom_list_path)
            return file_to_open, False
        else:
            file_to_open = file_to_check

        self.possible_words = file_to_open.read_text(encoding="utf-8").splitlines()
        return file_to_open, True

    def get_word_to_guess(self) -> None:
        self.secret_word: str = random.choice(self.possible_words).lower()

    def check_guess(self) -> bool:
        return self.current_guess in self.secret_word

    def check_invalid(self, guess: str) -> bool:
        previously_guessed: bool = guess in self.guessed_letters
        invalid_length: bool = len(guess) != 1
        is_not_letter: bool = not guess.isalpha()

        is_invalid: bool = previously_guessed or invalid_length or is_not_letter

        return is_invalid

    def check_game_won(self) -> bool:
        for letter in self.secret_word:
            if letter not in self.guessed_letters:
                return False
        return True

    def check_game_over(self) -> bool:
        if self.incorrect_guesses_count >= self.max_incorrect_guesses:
            return True
        return False

    def guesses_remaining(self) -> int:
        return self.max_incorrect_guesses - self.incorrect_guesses_count

    def get_correct_guesses(self) -> list[str]:
        return sorted([x for x in self.guessed_letters
                       if x in self.secret_word])

    def get_placeholder(self) -> str:
        placeholder: str = self.secret_word
        for char in placeholder:
            if char not in self.guessed_letters:
                placeholder = placeholder.replace(char, "_")
        return placeholder


# View-klassen hanterar allt som visas för spelaren och hanterar input
class HangmanView:
    """En klass som hanterar de synliga delarna av spelet, det som kallas för
    "vyn".
    Vyn ska inte behöva veta någonting om modellen."""

    def display_current_state(self,
                              word_length: int,
                              guessed_letters: set[str],
                              incorrect_guesses_count: int,
                              guesses_remaining: int,
                              correct_guesses: list[str] | None = None,
                              placeholder: str | None = None,
    ) -> None:
        print(f"Det hemliga ordet är {word_length} tecken långt.")
        if len(guessed_letters) > 0:
            self.display_all_guesses(guessed_letters)
            if correct_guesses is not None:
                self.display_correct_guesses(correct_guesses)
            print(f"Du har gissat fel {incorrect_guesses_count} gånger.")
        print(f"Du har {guesses_remaining} gissningar kvar.\n")
        if placeholder is not None:
            self.display_placeholder(placeholder)

    def display_all_guesses(self, guessed_letters: set[str]) -> None:
        print("Du har gissat dessa bokstäver:",
              *sorted(list(guessed_letters)))

    def display_correct_guesses(self, correct_guesses: list[str]) -> None:
        if correct_guesses:
            print("Av de gissade bokstäverna finns dessa i det hemliga ordet:",
                  *correct_guesses)

    def display_placeholder(self, placeholder: str) -> None:
        print(f"Det hemliga ordet är: {placeholder}")

    def ask_load_wordlist(self, has_custom_list: bool) -> str:
        return input(f"Vill du ladda in en {"ny " if has_custom_list else ""}"
                     f"ordlista? ja/NEJ (Lämna blankt för "
                     f"nej.) ").casefold()

    def ask_wordlist_path(self) -> str:
        return input("Skriv in namnet på den fil som du vill ladda in: ")

    def display_file_not_found(self, fallback_path,
                               custom_list_path: str) -> None:
        print(f"Det finns ingen fil som heter det som skrevs in, "
              f"{"standardlistan" if not custom_list_path else custom_list_path} "
              "används.")

    def get_guess(self) -> str:
        guess: str = input(
            "Gissa en bokstav eller lämna tomt för att avsluta omgången: ")
        return guess

    def display_correct_guess(self, letter: str) -> None:
        print(f"\n{letter} finns i det hemliga ordet.")

    def display_incorrect_guess(self, letter: str) -> None:
        print(f"\n{letter} finns inte i det hemliga ordet.")

    def display_game_won(self) -> None:
        print("Du vann!")

    def display_game_over(self) -> None:
        print("Game over!")

    def display_secret(self, secret_word: str) -> None:
        print(f"Det hemliga ordet var {secret_word}")

    def ask_play_again(self) -> str:
        return input("Vill du köra igen? Lämna blankt om du vill avsluta.\n>>>")


# Controller-klassen kopplar ihop Model och View och styr spelets flöde.
class HangmanController:

    def __init__(self) -> None:
        self.model: HangmanModel = HangmanModel()
        self.view: HangmanView = HangmanView()

    def _handle_wordlist_loading(self) -> None:
        custom_list = self.view.ask_load_wordlist(
            bool(self.model.custom_list_path))
        if custom_list == "ja".casefold():
            path = self.view.ask_wordlist_path()
            file_to_open, success = self.model.load_words_from_file(path)
        else:
            file_to_open, success = self.model.load_words_from_file()
        if not success:
            self.view.display_file_not_found(
                file_to_open, self.model.custom_list_path)
            self.model.possible_words = file_to_open.read_text(
                encoding="utf-8").splitlines()

    def game_loop(self) -> None:
        self._handle_wordlist_loading()
        self.model.setup()
        while not self.model.game_is_finished:
            self.view.display_current_state(
                len(self.model.secret_word),
                self.model.guessed_letters,
                self.model.incorrect_guesses_count,
                self.model.guesses_remaining(),
                self.model.get_correct_guesses(),
                self.model.get_placeholder(),
            )
            self._make_guess()

    def _make_guess(self) -> None:
        guess: str = ""

        while self.model.check_invalid(guess):
            guess = self.view.get_guess()
            if not guess:
                self.model.game_is_finished = True
                return
        self._register_guess(guess)
        self._evaluate_guess()

    def _register_guess(self, guess: str) -> None:
        self.model.guessed_letters.add(guess)
        self.model.current_guess = guess

    def _evaluate_guess(self) -> None:
        guess_is_correct: bool = self.model.check_guess()
        if guess_is_correct:
            self._correct_guess()
        else:
            self._incorrect_guess()

    def _correct_guess(self) -> None:
        self.view.display_correct_guess(self.model.current_guess)
        if self.model.check_game_won():
            self.view.display_game_won()
            self.end_game()

    def _incorrect_guess(self) -> None:
        self.view.display_incorrect_guess(self.model.current_guess)
        self.model.incorrect_guesses_count += 1
        if self.model.check_game_over():
            self.view.display_game_over()
            self.end_game()

    def end_game(self) -> None:
        self.view.display_secret(self.model.secret_word)
        self.model.game_is_finished = True


def main() -> None:
    controller = HangmanController()
    while True:
        controller.game_loop()
        if not controller.view.ask_play_again():
            break


if __name__ == "__main__":
    main()
