"""Close view of single ingredients, for judging surfaces. args: out.png device samples"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import menu; from menu import *
a = sys.argv[sys.argv.index("--") + 1:]; reset(5); table("dark_wooden_planks", 0.10, 0.25, bright=0.95); its = []
def put(o, x, y, z, rot=(0, 0, 0)): o.location = (x, y, z); o.rotation_euler = rot; its.append(o)
put(shrimp(1, 1.18, True), -0.62, 0.10, 0.11, (0, 0, 0.0)); put(shrimp(4, 1.18, True), 0.62, -0.05, 0.11, (0, 0, 2.4))
area((-3.7, 4.4, 4.5), (0, 0, 0.2), 1450, 3.8, (1.0, 0.89, 0.75)); area((4.5, -1.8, 3.6), (0, 0, 0.2), 330, 4.5, (1.0, 0.94, 0.86)); world("warm_restaurant", 0.45, 2.2); camera((0, -3.4, 2.9), (0.02, 0.0, 0.1), 66, 9.0, (0, -0.3, 0.2)); weather(); use_device(a[1]); quality(int(a[2]), (1400, 800), threshold=0.04); render(a[0])
