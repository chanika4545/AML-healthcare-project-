# Defines this reusable function.
def forecast(admissions, beds):
 # Stores the value needed for the next step.
 daily=max(1,admissions/14); occ=sum(1 for b in beds if b.status=='OCCUPIED'); cap=max(1,len(beds));
 # Returns the result to the caller.
 return {'tomorrow':round(daily),'next_3_days':round(daily*3),'next_7_days':round(daily*7),'occupancy_pct':round(100*occ/cap,1)}
