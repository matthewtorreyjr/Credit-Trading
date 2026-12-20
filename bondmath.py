#by matthew torrey
# basic fixed income pricing, 
# price from yield, 
# yield from price, 
# newton-rapheson, 
# duration, 
# mod duration, 
# dv01
# convexity
# yield to worst

import numpy as np

import pandas as pd

# Calculate price from yield

def price_from_yield(face, coupon_rate, ytm, years, coupon_freq = 2, redemption=None):
    if redemption is None:
        redemption = face
    c = face * (coupon_rate/coupon_freq)
    y = ytm / coupon_freq
    n = int(years*coupon_freq)
    price = 0.0
    for t in range(1, n+1):
        price += c / (1+y)**t
    price += redemption / (1+y)**n    #redemption becomes face
    return price

print(round(price_from_yield(100, 0.05, 0.06, 10), 2))   # test print should be -----> $92.56
#print -- input face, coupon rate ytm, years , coup freq and if redemption 

#Calculate yield from Price
def yield_from_price(price, face, coupon_rate, years, coupon_freq=2, tol=1e-8):   #edit tol for more precision
    high = 1.0
    low = 0.0
    for i in range(200):
        mid = (high + low)/2
        guess_price = price_from_yield(face, coupon_rate, mid, years, coupon_freq)
        if abs(guess_price-price)<tol:
            return mid
        if guess_price > price:
            low = mid
        else:
            high = mid
    return mid        



print(round(yield_from_price(92.5613, 100, 0.05, 10), 4))   # other test print should be 0.06
#Print, need price, face, coupon rate, maturity, coupon frequency see above


#newton rapheson pricing

def yield_newton(price, face, coupon_rate, years, coupon_freq=2,redemption=None, tol=1e-8):
    y = coupon_rate
    h = 1e-6 #shock value
    for i in range(200):
        guess_price = price_from_yield(face, coupon_rate, y, years, coupon_freq, redemption)
        error = guess_price - price
        if abs(error)<tol:
            return y
        p_up = price_from_yield(face, coupon_rate, y+h, years, coupon_freq, redemption)
        p_down = price_from_yield(face, coupon_rate, y-h, years, coupon_freq, redemption)
        slope = (p_up-p_down)/ (2*h)
        y = y - error / slope
    return y


print(round(yield_newton(92.5613, 100, 0.05, 10), 4))    # example print should be 0.06 / yield of 6%
     


#Duration, Modified Duration, DV01
def duration(face, coupon_rate, ytm, years, coupon_freq=2):
    c = face * (coupon_rate / coupon_freq)
    y = ytm / coupon_freq
    n = int(round(years * coupon_freq))
    t = np.arange(1, n+1)
    cf = np.full(n, c) #array using coupon and periods
    cf[-1] += face #last payment period add back face
    pv = cf / (1+y)**t
    px = np.sum(pv)  #price is sum of pv
    w = pv/px
    D_periods = np.sum(w*t)
    D = D_periods / coupon_freq #macauley duration
    Dm = D / (1+y)  #modified duration
    dv01 = Dm * px * 0.0001

    return px, D, Dm, dv01


p, d, dm, dv = duration(100, 0.05, 0.06, 10)  
print(round(p, 4), round(d, 3), round(dm, 3), round(dv,4))   # sample output if correct should get 
#92.5613(price)  
#7.895(mac dur)  
# 7.665 (mod dur) 
# 0.0709(dv01)

#Convexity
def convexity(face, coupon_rate, ytm, years, coupon_freq=2):
    c = face * (coupon_rate / coupon_freq)
    y = ytm / coupon_freq
    n = int(round(years*coupon_freq))
    t = np.arange(1,n+1)
    cf = np.full(n,c)
    cf[-1] += face
    pv = cf / (1+y)**t
    px = np.sum(pv)
    bottom = px * (1+y)**2 * coupon_freq**2
    conv = np.sum(t*(t+1)*pv) / bottom

    return px, conv

p, cx = convexity(100, 0.05, 0.06, 10)   
print(round(p, 4), round(cx, 2))
#sample print above should get you price =92.5613, convexity 71.79          

#yield to worst, when printing add years and the call price to accurately get YTW
def ytw(price, face, coupon_rate, years, call_schedule, coupon_freq = 2):
    scenarios = call_schedule + [(years, face)]
    results = []
    for yrs, redemption in scenarios:
        y = yield_newton(price, face, coupon_rate, yrs, coupon_freq, redemption)
        results.append((y, yrs))
    worst = min(results)
    return worst


y, yrs = ytw(105, 100, 0.07, 10, [(7, 100)])
print(f"{y*100:.3f}%", f"{yrs} yrs")  # print w F string to round to 3 digs
# 