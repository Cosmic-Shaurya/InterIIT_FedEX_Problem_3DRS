# FedEX Package fitting problem

## Overview

Kindly note that this project was done a long time ago (December 2024) and was not uploaded to github. I have only uploaded it now (June 2026).

This algorithm aims to solve a very specific problem of fitting various packages into various containers. There are multiple types of packages and containers, each with their own weights, volumes and associated costs. The exact problem is given in the pdf.

## Files

3DRS.py - This is the main file, it contains the core logic for fitting packages.

Plan.docx - This is a summary of the entire algorithm that I planned out before beginning to code.

FedEx_MidPrep_InterIIT_TechMeet.pdf - Describes the problem statement.

ObjectGeneratorUnit.py - Randomly generates packages and ulds. Note that this will not generate very good or realistic data, it is only good for debugging.

ObjectPlotter.py - This is a tool used to visualize packages in a given ULD. Very useful for debugging. The data itself is hardcoded so you will have to modify the file to test new data.

packages.txt & ulds.txt - These are the files that 3DRS.py reads. Note that the Object generator unit will overwrite these files.

real_data_packages.csv & real_data_ulds.csv - This is the actual data provided for Inter IIT. Unlike the randomly generated data, this data is actually good.

## Result

The algorithm does quite well overall (on the real data provided by Inter IIT) managing to fit all priority packages and around 70% of all economy packages, with reasonable costs as well.