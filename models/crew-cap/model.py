# texture: 1024
# Somebody at the wheel: a man of some age, with a cap and a lime vest. Metres, Z up, they face -Y.
# standing apart: any
# one body: a_
# joined: a_* a_*
from seats import *

who = crew("cap")
driver = Driver("a", spot(0, 0), dict(man=1, age=48, kin=(0.15, 0.05, 0.80), muscle=0.3, weight=0.35, nose_scale_horiz_incr=0.3), sitting(who[0]), cap="fabric_navy", hat=None, glass=None, gloves=None, vest="fabric_lime", shirt="fabric_grey", legs="fabric_navy", hair="fabric_hair_grey", shave=0.7)
show(driver)
takes(driver, who)
save()
