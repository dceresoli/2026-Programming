#!/usr/bin/env python
# coding: utf-8

# # Programming for Chemistry 2026/2027 @ UniMI
# 
# ![logo](logo_small.png "Logo")
# 
# ## Lecture 13: Applications to chemistry
# 
# In this lecture we'll use combine *linar algebra* and the `formula_to_dict()` function we created in lecture 6 to balance chemical equations. 

# ## 1. Chemical equations as linear systems
# 
# **TL;DR** ...balancing a chemical equation is equaivalent to solving a system of equations.
# 
# To make it simple let’s start with a simple chemical reaction:
# 
# $CH_4 + O_2 \rightarrow CO_2 + H_2O$
# 
# We are trying to determine the values of the coefficients in front of each compound so to start let’s give each coefficient a letter value of $x_0, x_1, x_2, x_3$:
# 
# $x_0 CH_4 + x_1 O_2 \rightarrow x_2 CO_2 + x_3 H_2O$
# 
# First, let's bring the *r.h.s.* to the *l.h.s.*:
# 
# $x_0 CH_4 + x_1 O_2 - x_2 CO_2 - x_3 H_2O \rightarrow 0$
# 
# From looking at the equation, it can be seen that there are only three elements: C, H and O. Let's write a equation to balance each element:
# 
# | element | equation |
# | --- | --- |
# | C | x0 - x2 = 0 |
# | H | 4 x0 - 2 x3 = 0 | 
# | O | 2 x1 - 2 x2 - x3 = 0 |

# In matrix form this is $A x = 0$, where $x = [x_0, x_1, x_2, x_3]$ and:
# \begin{equation}
# A=\begin{pmatrix}
#    1 &  0 & -1 &  0 \\
#    4 &  0 &  0 & -2 \\
#    0 &  2 & -2 & -1 \\
# \end{pmatrix}
# \end{equation}
# 
# Thus the chemical equation has been turned into a system of **(3 equations, 4 unknowns)** i.e. **(number of elements, number of molecules)**.

# This system of equations is **overdetermined** (i.e. there is an infinite number of solutions). To solve it, we can calculate the **null space** of $A$ which is the set of vectors $x$ that solve the equation $A x = 0$. The results is $x=[1,2,1,2]$, that is:
# 
# $1\cdot CH_4 + 2\cdot O_2 \rightarrow 1\cdot CO_2 + 2\cdot H_2O$
# 
# This may seem an overkill, since this chemical equation is sufficiently simple that can be balanced at first sight. Try to balance this one:
# 
# $MnS + As_2Cr_{10}O_{35} + H_2SO_4 \rightarrow HMnO_4 + AsH_3 + CrS_3O_{12} + H_2O$.

# ### 1.1 Import the needed packages...
# ... and let's form a list with reactants and products.

# In[1]:


import numpy as np
import scipy
import math

from parse_chemical_formula import formula_to_dict


# In[2]:


# Given a chemical equation in a string like "O2 + H2 = H2O", write a function
# that splits the string and returns a list of reactants and a list of products

def get_reactants_prodcuts(eq):
    lhs, rhs = eq.split('=')
    reactants = [x.strip() for x in lhs.split('+')]
    products = [x.strip() for x in rhs.split('+')]
    return reactants, products




# ### 1.2 Build the $A$ matrix and solve $Ax = 0$

# In[4]:


# Write a function that build the A matrix, given the list of reactants
# and products. Use formula_to_dict to extract the chemical formula

def build_matrix(reactants, products, debug=False):
    # number of molecules
    nmols = len(reactants) + len(products)
    
    # count number of elements
    elements = []
    for m in reactants + products:
        for f in formula_to_dict(m).keys():
            if f not in elements:
                elements.append(f)
    
    nelements = len(elements)

    if debug:
        print('molecules =', reactants+products)
        print('elements =', elements)

    A = np.zeros((nelements,nmols), dtype=np.float64)

    # fill the matrix: for each molecule (colunm), fill the corresponding
    # row (element) with the proper coefficient
    for i in range(len(reactants)):
        mydict = formula_to_dict(reactants[i])
        for j in range(nelements):
            if elements[j] in mydict:
                A[j,i] = mydict[elements[j]]

    # do the same for the products but with opposite sign
    for i in range(len(products)):
        mydict = formula_to_dict(products[i])
        for j in range(nelements):
            if elements[j] in mydict:
                A[j,i+len(reactants)] = -mydict[elements[j]]

    return A




# In[6]:


# Write a function to solve the homogenenous linear system.
# 1. To get the the null space, use 'scipy.linalg.null_space(A)'.
# 2. If the null space has zero length, there is no solution.
#    If the length is >1, there are more solutions and let's think more about it.
# 3. If the length is 1, find the least common multiple that makes it a vector of integers.
# 4. Check that the integer vector is the correct solution)

def solve_linear_system(A):
    # get the null space
    x = scipy.linalg.null_space(A)
    
    # check
    if x.shape[1] == 0:
        raise RuntimeError("the reaction cannot be balanced!")
    elif x.shape[1] > 1:
        raise RuntimeError("the reaction can be balanced in multiple ways!")
    
    # extract the vector, divide by the smallest value
    c = x[:,0]
    c = c / np.min(c)

    # find the l.c.m.
    for i in range(1,1000):
        cint = c*i
        if np.all( np.abs(np.round(cint) - cint) < 1e-9 ):
            break
    
    # check if the solution is correct
    zero = A @ cint
    if np.any(np.abs(zero) > 1e-9):
        raise RuntimeError("could not find integer coefficients")

    return cint


# In[7]:



# ### 1.3 Wrap up the functions in a single one `balance_chemical_equation(eq)`...
# ... that returns the balanced equation as a string.

# In[8]:


# write a function that calls get_reactants_products(), build_matrix() and
# solve_linear_system(), then returns the balanced reaction as a string
# like: "O2 + 2*H2 = 2*H2O"

def balance_chemical_reaction(eq):
    reactants, products = get_reactants_prodcuts(eq)
    A = build_matrix(reactants, products, debug=False)
    c = solve_linear_system(A)

    lhs = []
    for i in range(len(reactants)):
        coeff = int(round(c[i]))
        if coeff == 1:
            lhs.append(reactants[i])
        else:
            lhs.append(str(coeff)+'*'+reactants[i])

    rhs = []
    for i in range(len(products)):
        coeff = int(round(c[i+len(reactants)]))
        if coeff == 1:
            rhs.append(products[i])
        else:
            rhs.append(str(coeff)+'*'+products[i])

    return ' + '.join(lhs) + ' = ' + ' + '.join(rhs)        




