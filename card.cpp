#include <iostream>
#include <string>

std::string identifyCardType(const std::string& cardNumber) {
    int length = cardNumber.length();
    
    // Get first digit
    int firstDigit = cardNumber[0] - '0';
    
    // Get first two digits
    int firstTwoDigits = 0;
    if (length >= 2) {
        firstTwoDigits = (cardNumber[0] - '0') * 10 + (cardNumber[1] - '0');
    }
    
    // Get first four digits
    int firstFourDigits = 0;
    if (length >= 4) {
        firstFourDigits = (cardNumber[0] - '0') * 1000 + 
                          (cardNumber[1] - '0') * 100 + 
                          (cardNumber[2] - '0') * 10 + 
                          (cardNumber[3] - '0');
    }
    
    // Visa: starts with 4, length 13 or 16
    if (firstDigit == 4 && (length == 13 || length == 16)) {
        return "Visa";
    }
    
    // Mastercard: starts with 51-55 or 2221-2720, length 16
    if (length == 16) {
        if ((firstTwoDigits >= 51 && firstTwoDigits <= 55) ||
            (firstFourDigits >= 2221 && firstFourDigits <= 2720)) {
            return "Mastercard";
        }
    }
    
    // American Express: starts with 34 or 37, length 15
    if ((firstTwoDigits == 34 || firstTwoDigits == 37) && length == 15) {
        return "American Express";
    }
    
    // Discover: starts with 6011, 622126-622925, 644-649, or 65, length 16
    if (length == 16) {
        if (firstFourDigits == 6011 || 
            (firstFourDigits >= 622126 && firstFourDigits <= 622925) ||
            (firstTwoDigits >= 64 && firstTwoDigits <= 65)) {
            return "Discover";
        }
    }
    
    // Diners Club: starts with 36 or 38, length 14
    if ((firstTwoDigits == 36 || firstTwoDigits == 38) && length == 14) {
        return "Diners Club";
    }
    
    // JCB: starts with 3528-3589, length 16
    if (length == 16 && firstFourDigits >= 3528 && firstFourDigits <= 3589) {
        return "JCB";
    }
    
    // Maestro: starts with 5018, 5020, 5038, 5893, 6304, 6759, 6761, 6762, 6763
    if (length >= 12 && length <= 19) {
        if (firstFourDigits == 5018 || firstFourDigits == 5020 || 
            firstFourDigits == 5038 || firstFourDigits == 5893 ||
            firstFourDigits == 6304 || firstFourDigits == 6759 || 
            firstFourDigits == 6761 || firstFourDigits == 6762 || 
            firstFourDigits == 6763) {
            return "Maestro";
        }
    }
    
    return "Unknown";
}

int getDigit(const int number) {
    return number % 10 + (number / 10 % 10);
}

int sumOddDigits(const std::string& cardNumber) {
    int sum = 0;
    for(int i = cardNumber.size() - 1; i >= 0; i -= 2) {
        sum += cardNumber[i] - '0';
    }
    return sum;
}

int sumEvenDigits(const std::string& cardNumber) {
    int sum = 0;
    for(int i = cardNumber.size() - 2; i >= 0; i -= 2) {
        sum += getDigit((cardNumber[i] - '0') * 2);
    }
    return sum;
}

int main() {
    std::string cardNumber;
    
    std::cout << "Enter a credit card #: ";
    std::cin >> cardNumber;
    
    // Identify card type
    std::string cardType = identifyCardType(cardNumber);
    std::cout << "Card Type: " << cardType << std::endl;
    
    // Validate using Luhn algorithm
    int result = sumEvenDigits(cardNumber) + sumOddDigits(cardNumber);
    
    if(result % 10 == 0) {
        std::cout << cardNumber << " is valid" << std::endl;
    }
    else {
        std::cout << cardNumber << " is not valid" << std::endl;
    }
    
    return 0;
}