#pragma once
#include <iostream>
#include <string>
#include <vector>
#include <functional>
#include <complex>
#include <cmath>

namespace UnitTest {

// Structure to hold test case information
struct TestCase {
    std::string name;
    std::function<void()> function;
};

// Global registry for all test cases
inline std::vector<TestCase>& get_test_registry() {
    static std::vector<TestCase> registry;
    return registry;
}

// Class to automatically register a test case upon construction
class TestRegistrar {
public:
    TestRegistrar(const std::string& name, std::function<void()> func) {
        get_test_registry().push_back({name, func});
    }
};

// --- Assertion Macros ---
#define TEST_CASE(name) \
    void test_##name(); \
    static UnitTest::TestRegistrar registrar_##name(#name, test_##name); \
    void test_##name()

#define ASSERT_TRUE(condition) \
    if (!(condition)) { \
        std::cerr << "  Assertion failed: " #condition << " at " << __FILE__ << ":" << __LINE__ << std::endl; \
        throw std::runtime_error("Assertion failed"); \
    }

#define ASSERT_COMPLEX_EQUAL(c1, c2, tol) \
    if (std::abs((c1).real() - (c2).real()) > (tol) || std::abs((c1).imag() - (c2).imag()) > (tol)) { \
        std::cerr << "  Assertion failed: " << (c1) << " != " << (c2) << " at " << __FILE__ << ":" << __LINE__ << std::endl; \
        throw std::runtime_error("Complex assertion failed"); \
    }

// --- Test Runner ---
inline int run_all_tests() {
    int passed_count = 0;
    int failed_count = 0;
    const auto& all_tests = get_test_registry();

    std::cout << "Running " << all_tests.size() << " test cases..." << std::endl;
    std::cout << "----------------------------------------" << std::endl;

    for (const auto& test : all_tests) {
        std::cout << "[ RUN      ] " << test.name << std::endl;
        try {
            test.function();
            std::cout << "[       OK ] " << test.name << std::endl;
            passed_count++;
        } catch (const std::exception& e) {
            std::cout << "[  FAILED  ] " << test.name << std::endl;
            failed_count++;
        } catch (...) {
            std::cout << "[  FAILED  ] " << test.name << " (Unknown exception)" << std::endl;
            failed_count++;
        }
    }

    std::cout << "----------------------------------------" << std::endl;
    std::cout << passed_count << " test(s) passed." << std::endl;
    if (failed_count > 0) {
        std::cout << failed_count << " test(s) failed." << std::endl;
    }
    return failed_count;
}

} // namespace UnitTest
