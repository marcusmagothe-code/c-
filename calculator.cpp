#include <iostream>
#include <string>
#include <sstream>
#include <cctype>

// Operation functions
double add(double a, double b) {
    return a + b;
}

double subtract(double a, double b) {
    return a - b;
}

double multiply(double a, double b) {
    return a * b;
}

double divide(double a, double b) {
    if (b == 0) {
        throw std::runtime_error("Error: Division by zero");
    }
    return a / b;
}

// Trim whitespace from both ends of a string
std::string trim(const std::string& str) {
    size_t first = str.find_first_not_of(" \t\n\r");
    if (first == std::string::npos) return "";
    size_t last = str.find_last_not_of(" \t\n\r");
    return str.substr(first, last - first + 1);
}

// Parse and evaluate expression
bool evaluateExpression(const std::string& expr, double& result) {
    std::string trimmedExpr = trim(expr);
    
    if (trimmedExpr.empty()) {
        std::cout << "Error: Empty expression\n";
        return false;
    }
    
    // Find the operator position
    size_t opPos = std::string::npos;
    char op = '\0';
    
    // Search for operators (from left to right, skipping first char for negative numbers)
    for (size_t i = 1; i < trimmedExpr.length(); ++i) {
        char c = trimmedExpr[i];
        if (c == '+' || c == '-' || c == '*' || c == '/') {
            opPos = i;
            op = c;
            break;
        }
    }
    
    // Check if operator was found
    if (opPos == std::string::npos) {
        std::cout << "Error: No valid operator found (use +, -, *, /)\n";
        return false;
    }
    
    // Extract operands
    std::string leftStr = trim(trimmedExpr.substr(0, opPos));
    std::string rightStr = trim(trimmedExpr.substr(opPos + 1));
    
    if (leftStr.empty() || rightStr.empty()) {
        std::cout << "Error: Missing operand\n";
        return false;
    }
    
    // Convert strings to numbers
    double left, right;
    try {
        size_t leftPos, rightPos;
        left = std::stod(leftStr, &leftPos);
        right = std::stod(rightStr, &rightPos);
        
        // Check if entire strings were converted
        if (leftPos != leftStr.length() || rightPos != rightStr.length()) {
            std::cout << "Error: Invalid number format\n";
            return false;
        }
    } catch (const std::exception&) {
        std::cout << "Error: Invalid number format\n";
        return false;
    }
    
    // Perform calculation using switch statement
    try {
        switch (op) {
            case '+':
                result = add(left, right);
                break;
            case '-':
                result = subtract(left, right);
                break;
            case '*':
                result = multiply(left, right);
                break;
            case '/':
                result = divide(left, right);
                break;
            default:
                std::cout << "Error: Unsupported operator '" << op << "'\n";
                return false;
        }
    } catch (const std::exception& e) {
        std::cout << e.what() << '\n';
        return false;
    }
    
    return true;
}

int main() {
    std::cout << "=== Expression Calculator ===\n";
    std::cout << "Supported operators: + - * /\n";
    std::cout << "Example: 12 + 5\n";
    std::cout << "Type 'exit' to quit\n\n";
    
    std::string input;
    
    while (true) {
        std::cout << "> ";
        std::getline(std::cin, input);
        
        // Check for exit command
        std::string trimmedInput = trim(input);
        if (trimmedInput == "exit" || trimmedInput == "quit") {
            std::cout << "Goodbye!\n";
            break;
        }
        
        // Evaluate expression
        double result;
        if (evaluateExpression(input, result)) {
            std::cout << "= " << result << "\n\n";
        } else {
            std::cout << '\n';
        }
    }
    
    return 0;
}