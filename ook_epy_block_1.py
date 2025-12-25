"""
Embedded Python Blocks:

Each time this file is saved, GRC will instantiate the first class it finds
to get ports and parameters of your block. The arguments to __init__  will
be the parameters. All of them are required to have default values!
"""

import numpy as np
from gnuradio import gr


class blk(gr.sync_block):  # other base classes are basic_block, decim_block, interp_block
    """Embedded Python Block example - a simple multiply const"""

    def __init__(self):  # only default arguments here
        """arguments to this function show up as parameters in GRC"""
        gr.sync_block.__init__(
            self,
            name='Embedded Python Block',   # will show up in GRC
            in_sig=[np.float32],
            out_sig=[]
        )
        # if an attribute with the same name as a parameter is found,
        # a callback is registered (properties work, too).
        self.code = []
        self.one = 0
        self.zero = 0
        self.packet = False
        self.bin = []
        self.samp_now = None
        self.samp_before = None

    def work(self, input_items, output_items):
        input = input_items[0]
        
        # Packet detected
        if 1 in input:
        	self.packet = True
        
        if self.packet:
        	if self.samp_before == None:
        		self.samp_before = input[0]
        		self.samp_now = input[0]
        	for i in input:
        		self.samp_before = self.samp_now
        		self.samp_now = i
        		
        		# Count samples
        		if self.samp_now == 0:
        			self.zero += 1
        		else:
        			self.one += 1
        		
        		# Check for switch between states (signal goes from 0 -> 1 or 1 -> 0)
        		if self.samp_before != self.samp_now:
        			if self.samp_before == 0:
        				self.code.append([self.zero, 0])
        				self.zero = 0
        			else:
        				self.code.append([self.one, 1])
        				self.one = 0
        		
        		# Detect end of package
        		if self.zero > 20: # if more than 20 zeros are received the package has ended
        			self.bin = []
        			self.packet = False
        			self.samp_before = None
        			
        			# From here the code is just to print something readable
        			# Read the explanation to understand what is happening
        			if len(self.code) > 20: # Check if there is at least something
        				if self.code[0][1] == 0:
        					if self.code[0][0] > 20:
        						self.code = self.code[1:] # Sometimes self.code start with a bunch of zeros and this removes them
        				for j in range(len(self.code)):
        					if j%2 == 0:
        						if self.code[j][0] > 10:
        							self.bin.append(1)
        						else:
        							self.bin.append(0)
        				
        				if len(self.bin) == 25:
        					print(self.bin)
        			self.code = []
        	
        return len(input_items[0])
