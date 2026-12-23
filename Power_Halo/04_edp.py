from importlib import import_module
power,delay=import_module('03_pdp').measure('02_dynamic',.25,True)
energy=power*120/2
print('per transition aJ',energy,'EDP J s',energy*delay*1e-30)
