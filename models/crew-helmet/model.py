# texture: 1024
# Somebody on a machine with no doors: a man with a helmet, ear muffs and gloves. Metres, Z up, they face -Y.
# standing apart: any
# one body: a_
# joined: a_* a_*
from seats import *

who = crew("helmet")
driver = Driver("a", spot(0, 0), dict(man=1, age=33, kin=(0.80, 0.05, 0.15), muscle=0.4, weight=0.1), sitting(who[0]), hat="shell_yellow", muffs=True, glass=None, vest="fabric_orange", shirt="fabric_grey", legs="fabric_navy", hair="fabric_hair_black", skin="skin_dark")
show(driver)
takes(driver, who)
save()
