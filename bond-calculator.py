import streamlit as st
import pandas as pd

def calculate_bond_price(face_value, coupon_rate, ytm, years, frequency):
    # Adjust rates for frequency (e.g., Semi-annual for many Indian G-Secs)
    periods = years * frequency
    coupon_payment = (coupon_rate / 100 * face_value) / frequency
    periodic_ytm = (ytm / 100) / frequency
    
    # Calculate Present Value of Coupons and Face Value
    # Formula: PV = C * [(1 - (1 + r)^-n) / r] + [F / (1 + r)^n]
    if periodic_ytm > 0:
        coupons_pv = coupon_payment * ((1 - (1 + periodic_ytm)**-periods) / periodic_ytm)
        face_value_pv = face_value / (1 + periodic_ytm)**periods
    else:
        # If YTM is 0, price is just the sum of all cash flows
        coupons_pv = coupon_payment * periods
        face_value_pv = face_value
        
    bond_price = coupons_pv + face_value_pv
    return round(bond_price, 2), coupon_payment

# --- UI Setup ---
st.header("🇮🇳 Indian Bond Pricing Calculator")
st.write("Calculate the market value of Bonds, NCDs, or G-Secs.")

# --- Sidebar Inputs ---
with st.sidebar:
    st.subheader("Bond Details")
    face_val = st.number_input("Face Value (₹)", value=1000, step=100)
    coupon_rt = st.slider("Annual Coupon Rate (%)", 0.0, 15.0, 7.5, 0.05)
    ytm_rt = st.slider("Target Yield (YTM %) ", 0.0, 15.0, 7.0, 0.05)
    years_to_mat = st.number_input("Years to Maturity", value=5, min_value=1)
    
    # Frequency: Indian G-Secs are typically Semi-Annual (2)
    freq_options = {1: "Annual", 2: "Semi-Annual", 4: "Quarterly", 12: "Monthly"}
    freq = st.selectbox("Interest Payment Frequency", options=list(freq_options.keys()), 
                        index=1, format_func=lambda x: freq_options[x])

# --- Calculation ---
price, per_coupon = calculate_bond_price(face_val, coupon_rt, ytm_rt, years_to_mat, freq)

# --- Display Results ---
st.divider()
c1, c2, c3 = st.columns(3)

with c1:
    st.metric("Current Market Price", f"₹{price:,.2f}")
with c2:
    st.metric("Periodic Interest", f"₹{per_coupon:,.2f}")
with c3:
    total_int = (per_coupon * freq * years_to_mat)
    st.metric("Total Interest Earned", f"₹{total_int:,.2f}")

# Analysis Logic
if price > face_val:
    st.success(f"The bond is trading at a **Premium**. (Price > ₹{face_val})")
elif price < face_val:
    st.warning(f"The bond is trading at a **Discount**. (Price < ₹{face_val})")
else:
    st.info("The bond is trading at **Par**.")

# Cash Flow Visualization
st.subheader("Cash Flow Projection")
years_list = list(range(1, years_to_mat + 1))
cash_flows = [per_coupon * freq] * (years_to_mat - 1) + [(per_coupon * freq) + face_val]

df_flow = pd.DataFrame({"Year": years_list, "Cash Flow (₹)": cash_flows})
st.bar_chart(data=df_flow, x="Year", y="Cash Flow (₹)")

st.caption("Note: The final year includes the return of the Face Value (Principal).")