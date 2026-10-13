
cmake_minimum_required(VERSION 3.20)

project(TrimTitan
    VERSION 0.1.0
    DESCRIPTION "Large-file packaging and peer-to-peer transfer"
    LANGUAGES CXX
)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

find_package(OpenSSL REQUIRED COMPONENTS Crypto)
find_package(ZLIB REQUIRED)

add_executable(trimtitan
    cpp/src/main.cpp
    cpp/src/chunker.cpp
    cpp/src/hasher.cpp
    cpp/src/compressor.cpp
)

target_include_directories(trimtitan PRIVATE cpp/include)
target_link_libraries(trimtitan PRIVATE OpenSSL::Crypto ZLIB::ZLIB)

if(MSVC)
    target_compile_options(trimtitan PRIVATE /W4 /permissive-)
else()
    target_compile_options(trimtitan PRIVATE -Wall -Wextra -Wpedantic)
endif()

include(CTest)

if(BUILD_TESTING)
    add_executable(trimtitan_tests
        cpp/tests/chunker_tests.cpp
        cpp/src/chunker.cpp
        cpp/src/hasher.cpp
        cpp/src/compressor.cpp
    )

    target_include_directories(trimtitan_tests PRIVATE cpp/include)
    target_link_libraries(trimtitan_tests PRIVATE OpenSSL::Crypto ZLIB::ZLIB)

    if(MSVC)
        target_compile_options(trimtitan_tests PRIVATE /W4 /permissive-)
    else()
        target_compile_options(trimtitan_tests PRIVATE -Wall -Wextra -Wpedantic)
    endif()

    add_test(NAME TrimTitanTests COMMAND trimtitan_tests)
endif()
