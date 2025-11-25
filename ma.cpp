#include <iostream>
using namespace std;

int main() {
    int num, reversed = 0;

    cout << "Enter a number: ";
    cin >> num;

    while (num > 0) {
        int digit = num % 10;               // extract last digit
        reversed = reversed * 10 + digit;   // append to reversed number
        num = num / 10;                     // remove last digit
    }

    cout << "Reversed number: " << reversed << endl;

    return 0;
}
