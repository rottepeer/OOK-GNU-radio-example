# GNU radio OOK example
This GNU radio project receives a 433MHz OOK (On/Off Keying) signal from a cheap AliExpress wireless button and prints out the transmission as a series of bits. I included an image of my button in the `/img` folder.
## Requirements
- SDR
- Antenna
- Signal source
- GNU Radio

The SDR I used for this was the RTL-SDR V3, but anything should work as this is a really easy signal to receive. I also used a 433MHz antenna from AliExpress.

## Explanation of the GNU Radio flowchart
![Flowchart](/img/flowchart.jpg)

From the signal source the complex samples go to a `Complex to Mag^2` block. That block returns the magnitude squared of the IQ sample. A stronger signal equals a higher magnitude. This magnitude is a float, but we want something binary so it goes to a `Threshold` block.

If the magnutide goes over 150m it returns 1, but if it goes under 50m it returns 0, kind of like a Schmitt trigger. That way we get either a 1 or a 0. From here we go to the `1 in N` block which downsamples the signal. Later I will explain how much we need to downsample. This we feed into the `Embedded Python Block`.
You can read the code in `ook_epy_block_1.py` or just open de GNU Radio file and view it there.

### How to calculate the 1 in N value
![Inspectrum](/img/inspectrum.jpg)

I used GQRX to record IQ samples of the transmission and loaded this into Inspectrum. 
From the inspectrum screenshot you can see that the symbol period equals 1.42507 ms, meaning that to transmit a one or zero it takes that amount of time.
We sample the signal at 2.4MHz, but we don't need all of those samples and processing each one of them requires a lot of CPU power. That is where the 1 in N block comes in handy. As the name suggests it only takes 1 sample every N samples it sees.

So let's say we want about 20 samples for each symbol. That means we need a sample every 1.42507/20 ms or at a frequency of 14034Hz. So the value of 1 in N must be aproximatly 171 (= 2,400,000/14034).

## How I print this as a binary code (kind of jank method)
A good example of how the self.code looks for the above signal is this
```
[[154, 0], [15, 1], [5, 0], [15, 1], [6, 0],
[15, 1], [5, 0], [15, 1], [5, 0], [5, 1],
[15, 0], [5, 1], [15, 0], [5, 1], [15, 0],
[16, 1], [5, 0], [15, 1], [5, 0], [5, 1],
[15, 0], [5, 1], [15, 0], [5, 1], [15, 0],
[5, 1], [15, 0], [5, 1], [15, 0], [5, 1],
[15, 0], [5, 1], [15, 0], [15, 1], [5, 0],
[5, 1], [15, 0], [16, 1], [5, 0], [5, 1]]
```

If the code starts with a bunch of zero I remove them, they are not part of the code.
From there you need to view the code in pairs of two. For example:
- [15, 1], [5, 0] -> the signal is 15 samples high and 5 low, therefore the transmitted bit is 1
- [15, 1], [6, 0] -> same as above but there are 6 lows. This is not a problem and the transmitted bit is 1
- [15, 1], [5, 0] -> same
- [15, 1], [5, 0] -> same
- [5, 1], [15, 0] -> the signal is 5 samples high and 15 low, therefore the transmitted bit is 0

Basically what I do to print the bits is to take from every pair the first element and check if the amount of samples is more than 10, if yes it is 1, else it is 0. Kind of trash but it works.

## Result
If everything goes well the result will look something like this:
![PLot](/img/plot.jpg)

![Code](/img/code.jpg)

As you can see the code is visualized in a `QT GUI Time Sink`, better known as an oscilloscope. The code is also printed as a list in the console.
