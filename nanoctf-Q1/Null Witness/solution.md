Credits: Praveen S ( Player )

Null Witnesses – Writeup

 Category :  OSINT / Digital 
 
 Forensics Approach The challenge 
 description mentioned: "Recover what you can, follow the evidence, and piece together what happened."
 
  The hint also pointed towards GitHub, so I decided to investigate GitHub repositories for any unusual activity.
  
   Investigation I started by looking for the GitHub repository in the nanoctf github  profile. 
   
   I found a public repository named ctfbox. 
   
   The repository had been updated recently, which caught my attention.
   
    Instead of looking only at the current files, I decided to inspect its recent commit history.
    
     I opened the latest commits and checked the changes made to the LICENSE file using the commit diff.
     
      That was where I found something interesting. A new piece of text had been inserted into the LICENSE file. 
      
      It contained a string in the flag format, which revealed the hidden flag. 
      
      
      Flag Found :  nanoCTF{the_archive_was_never_empty} 