#!/bin/sh
# Saves ChatGPT's answer (from the clipboard) into the answers folder.
# Use it from the cs340 folder like this:  sh scripts/save.sh sum

# Stop if the clipboard still has our question instead of the answer.
if pbpaste | grep -q "recovered from a compiled"; then
    echo "That is the question. Copy ChatGPT's answer first."
    exit 1
fi

# Stop if the clipboard is too short to be an answer.
if [ $(pbpaste | wc -l) -lt 3 ]; then
    echo "That is not an answer. Copy ChatGPT's answer first."
    exit 1
fi

file=answers/$1.txt
echo "Model: GPT 6.2" > $file
date "+Date: %B %d, %Y" >> $file
echo >> $file
pbpaste >> $file
echo "Saved $file"
