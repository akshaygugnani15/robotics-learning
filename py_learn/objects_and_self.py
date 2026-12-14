class Robot:
    def __init__(self,name):
        self.name = name
        self.battery = 100

    def move(self):
        self.battery -= 10
        print(f"{self.name} moved. Battery : {self.battery}")

    def charge(self, time):
        if time>=1:
            if self.battery == 100:
                print(f"{self.name} battery full")
            else:
                self.battery += 10
                print(f"{self.name} charged by 10 units")
                time -= 1
                self.charge(time)
        else:
            print(f"Done charging: {self.name}. Current battery: {self.battery}")

alpha = Robot("Alpha")
beta = Robot("Beta")

alpha.move()
alpha.charge(1)
beta.move()
alpha.move()
alpha.move()
alpha.charge(2)
beta.move()
beta.move()
beta.charge(4)