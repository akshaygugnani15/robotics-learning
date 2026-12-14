def say_hello():
    print("Hello, robot")

say_hello()
say_hello()

def drive(distance):
    print(f"Driving {distance} meters")

drive(2)
drive(5)

def percentage(x,y):
    return (x/y)*100

x = 33
y = 100
result = percentage(x,y)
print(f"The percenntage of {x} in {y} is {result}")

def turn_time(degrees):
    return degrees/90

degrees = 90
time = turn_time(degrees)
print(f"the time required for robot to turn {degrees} is {time}")

degrees = 180
time = turn_time(degrees)
print(f"the time required for robot to turn {degrees} is {time}")


degrees = 150
time = turn_time(degrees)
print(f"the time required for robot to turn {degrees} is {time}")