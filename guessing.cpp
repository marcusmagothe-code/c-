#include <iostream>
#include <ctime>
#include <cstdlib>
#include <limits>    // for std::numeric_limits
#include <cctype>    // for std::tolower

int main() {
    std::srand(std::time(nullptr));
    int random_no = std::rand() % 100 + 1;
    int number_of_attempts;

    std::cout << R"(
   .__                                               
   ____  __ __   ____   ______ _____|__| ____    ____      _________    _____   ____  
  / ___\|  |  \_/ __ \ /  ___//  ___/  |/    \  / ___\    / ___\__  \  /     \_/ __ \ 
 / /_/  >  |  /\  ___/ \___ \ \___ \|  |   |  \/ /_/  >  / /_/  > __ \|  Y Y  \  ___/ 
 \___  /|____/  \___  >____  >____  >__|___|  /\___  /   \___  (____  /__|_|  /\___  >
/_____/             \/     \/     \/        \//_____/   /_____/     \/      \/     \/ 
)" << std::endl;

    std::cout << "Choose your difficulty: EASY(e), MEDIUM(m), or HARD(h)\n";
    char difficulty;
    std::cin >> difficulty;
    difficulty = static_cast<char>(std::tolower(static_cast<unsigned char>(difficulty)));

    switch (difficulty) {
        case 'e': number_of_attempts = 15; break;
        case 'm': number_of_attempts = 8;  break;
        case 'h': number_of_attempts = 3;  break;
        default:
            std::cout << "Invalid input\n";
            return 0;
    }

    int initial_attempts = number_of_attempts;
    std::cout << "OK, you have " << number_of_attempts << " attempts. Good luck!\n";
    std::cout << "Guess a number between 1 and 100 (enter 0 to quit):\n";

    int tries = 0;

    while (number_of_attempts > 0) {
        int guess;

        // input validation
        if (!(std::cin >> guess)) {
            std::cin.clear();
            std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
            std::cout << "Invalid input. Enter 0 or a number 1–100.\n";
            continue;
        }
        if (guess < 0 || guess > 100) {
            std::cout << "Enter 0 or a number 1–100.\n";
            continue;
        }

        // rage quit
        if (guess == 0) {
            std::cout << "User has rage quitted. The answer was " << random_no << "\n";
            return 0;
        }

        // count a real attempt
        tries++;

        // win
        if (guess == random_no) {
            std::cout << "You have won!\n";
            std::cout << R"(                  
                  __ooooooooo__
              oOOOOOOOOOOOOOOOOOOOOOo
          oOOOOOOOOOOOOOOOOOOOOOOOOOOOOOo
       oOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOo
     oOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOo
   oOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOo
  oOOOOOOOOOOO*  *OOOOOOOOOOOOOO*  *OOOOOOOOOOOOo
 oOOOOOOOOOOO      OOOOOOOOOOOO      OOOOOOOOOOOOo
 oOOOOOOOOOOOOo  oOOOOOOOOOOOOOOo  oOOOOOOOOOOOOOo
oOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOo
oOOOO     OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO     OOOOo
oOOOOOO OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO OOOOOOo
 *OOOOO  OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO  OOOOO*
 *OOOOOO  *OOOOOOOOOOOOOOOOOOOOOOOOOOOOO*  OOOOOO*
  *OOOOOO  *OOOOOOOOOOOOOOOOOOOOOOOOOOO*  OOOOOO*
   *OOOOOOo  *OOOOOOOOOOOOOOOOOOOOOOO*  oOOOOOO*
     *OOOOOOOo  *OOOOOOOOOOOOOOOOO*  oOOOOOOO*
       *OOOOOOOOo  *OOOOOOOOOOO*  oOOOOOOOO*      
          *OOOOOOOOo           oOOOOOOOO*      
              *OOOOOOOOOOOOOOOOOOOOO*          
                   ""ooooooooo"")" << std::endl;

            std::cout << "The answer was " << random_no
                      << " and you guessed in " << tries << " "
                      << (tries == 1 ? "try.\n" : "tries.\n");

            int score = (initial_attempts - tries) * 10;
            if (score < 0) score = 0;
            std::cout << "Score: " << score << "\n";
            break;
        }

        // wrong guess → consume attempt and hint
        number_of_attempts--;
        std::cout << "You have " << number_of_attempts << " attempts left!!\n";

        int difference = guess - random_no;
        if (difference > 0) std::cout << "lower!!!\n";
        else                std::cout << "higher!!!\n";

        if (number_of_attempts == 0) {
            std::cout << "You are out of attempts, bruv!!!!!\n";
            std::cout << "The number was " << random_no << "\n";
        } else {
            std::cout << "Try again:\n";
        }
    }

    return 0;
}
