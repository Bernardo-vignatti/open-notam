# texture: 1024
# Somebody who works a machine on their feet, at its desk: a man with a helmet, ear muffs and gloves. Metres, Z up, they face -Y.
# standing apart: any
# one body: a_
# joined: a_* a_*
from seats import *

who = crew("stand")
driver = Driver("a", spot(0, 0), dict(man=1, age=40, kin=(0.05, 0.75, 0.20), muscle=0.3, weight=0.2), sitting(who[0]), hat="shell_white", muffs=True, glass=None, vest="fabric_lime", shirt="fabric_navy", legs="fabric_khaki", hair="fabric_hair_black")
show(driver)
takes(driver, who)
save()
