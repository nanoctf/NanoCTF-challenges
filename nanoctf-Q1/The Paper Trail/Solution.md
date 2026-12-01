The Magic bytes of PNG were replaced with PDF


running printf '\x89PNG\r\n\x1a\n' | dd of=document.pdf bs=1 count=8 conv=notrunc 

will recover it.

 