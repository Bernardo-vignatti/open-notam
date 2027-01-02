# texture: 1024
# Somebody at the wheel: a woman with her hair in a bun, and an orange vest. Metres, Z up, they face -Y.
# standing apart: any
# one body: a_
# joined: a_* a_*
from seats import *

who = crew("bun")
driver = Driver("a", spot(0, 0), dict(man=0, age=36, kin=(0.45, 0.10, 0.45), muscle=0.3, weight=0.15, tall=0.12), sitting(who[0]), hat=None, glass=None, gloves=None, vest="fabric_orange", shirt="fabric_navy", legs="fabric_khaki", hair="fabric_hair_black", bun=True, sleeves="short")
show(driver)
takes(driver, who)
save()
