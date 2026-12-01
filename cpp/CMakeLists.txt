cmake_minimum_required(VERSION 3.16)
project(LaboratorioExtra LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
add_executable(laboratorio_cpp laboratorio.cpp)
# [U2] La optimización de cola depende del compilador; no se presupone su aplicación.
