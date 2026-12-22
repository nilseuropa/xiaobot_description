cmake_minimum_required(VERSION 3.8)
project(xiaobot_description)

find_package(ament_cmake REQUIRED)

install(DIRECTORY config launch meshes urdf worlds
  DESTINATION share/${PROJECT_NAME}
)
install(PROGRAMS scripts/cmd_vel_relay.py
  DESTINATION lib/${PROJECT_NAME}
  RENAME cmd_vel_relay
)
install(FILES README.md DESTINATION share/${PROJECT_NAME})

ament_package()
