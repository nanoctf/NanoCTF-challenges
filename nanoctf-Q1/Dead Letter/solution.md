A strange text pop out 

`R1VSWF9VSVtVTFhMUFRCWk9QXkNZVUxMRUVDW19EXlBBXVxAUFFFSVlRSVtZTFlLUFFCSVhVSVdQTF9PUFZFSVdXSVJQXUxASUVHW09VW1JBVVVZRlJSX1xEUVBBXVxOUFNKSV5WWkNWXUxOQUVHUQ`

Decoding it from base 64 gives

`GURX_UI[ULXLPTBZOP^CYULLEEC[_D^PA]\@PQEIYQI[YLYKPQBIXUIWPL_OPVEIWWIRP]L@IEG[OU[RAUUYFRR_\DQPA]\NPSJI^VZCV]LNAEGQ`

Non sense, https://www.dcode.fr/cipher-identifier detects false positives.

Taking hints from dump: "repeating" and checking entropy points to XOR.

`0x00` to `0xFF` as XOR keys reveal nothing.

Running rockyou.txt gives `periodically` as key and `70 101 84 45 103 47 89 55 120 73 109 47 65 88 52 40 71 41 36 37 83 111 99 52 121 99 67 63 83 107 68 123 71 71 58` as decrypted content.

From decimal gives `FeT-g/Y7xIm/AX4(G)$%Soc4ycC?SkD{GG:`

Using https://www.dcode.fr/cipher-identifier detects Base 92

Which gives the url https://imgflip.com/i/b6lnjc

Which gives a pastebin link inside a pastebin link.

Flag: `nanoCTF{so_many_layers}`
