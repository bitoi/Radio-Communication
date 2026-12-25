function [y,z,cycles] = fir_extension_run(adc,b,port,bench,g)
% Empty port = simulation. bench=true expects four extra bytes per frame.
if nargin<4, bench=false; end
if nargin<5 || isempty(g), g=0.777941577874; end
adc = adc(:);
assert(numel(adc)==8000 && all(adc>=0 & adc<=4095 & adc==round(adc)))
adc=uint16(adc);
y=filter(b,1,(double(adc)*3.3/4095-1.65)/g);
z=nan(size(y)); cycles=nan(125,1);
if strlength(string(port))==0, return; end
[~,~,endian]=computer; assert(endian=='L','Requires little-endian host')
s=serialport(port,115200,"Timeout",5);
cleanup=onCleanup(@()delete(s));
pause(1); flush(s);
for q=0:124
    idx=64*q+(1:64);
    req=[uint8('FIR1') typecast(uint16(q),'uint8') uint8(64) ...
        reshape(typecast(adc(idx),'uint8'),1,[])];
    write(s,req,'uint8')
    h=reshape(uint8(read(s,7,'uint8')),1,[]);
    assert(isequal(h,[uint8('OUT1') req(5:7)]),'Invalid header, seq=%d',q)
    bytes=uint8(read(s,256+4*bench,'uint8'));
    assert(numel(bytes)==256+4*bench,'Short frame, seq=%d',q)
    z(idx)=double(typecast(bytes(1:256),'int32'))/10000;
    if bench, cycles(q+1)=double(typecast(bytes(257:260),'uint32')); end
end
end
