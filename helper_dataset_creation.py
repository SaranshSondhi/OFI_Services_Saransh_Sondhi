
# Create a comprehensive delivery tracking dataset
# This will simulate real-time delivery data with predicted vs actual delivery times

np.random.seed(42)

# Generate 150 delivery records
n_records = 150

# Generate Order IDs
order_ids = [f"ORD{str(i).zfill(6)}" for i in range(1, n_records + 1)]

# Generate order dates (last 60 days)
base_date = datetime(2025, 10, 29)
order_dates = [base_date - timedelta(days=np.random.randint(0, 60)) for _ in range(n_records)]

# Generate expected delivery times (2-5 days from order)
expected_days = np.random.choice([2, 3, 4, 5], n_records, p=[0.3, 0.4, 0.2, 0.1])
expected_delivery = [order_dates[i] + timedelta(days=int(expected_days[i])) for i in range(n_records)]

# Generate actual delivery times (with some delays)
delay_probability = 0.35  # 35% chance of delay
delays = []
actual_delivery = []

for i in range(n_records):
    if np.random.random() < delay_probability:
        # Delay between 1-5 days
        delay = np.random.randint(1, 6)
        delays.append(delay)
        actual_delivery.append(expected_delivery[i] + timedelta(days=delay))
    else:
        # On time or early
        delay = 0
        delays.append(0)
        actual_delivery.append(expected_delivery[i])

# Calculate delay impact
delay_days = [(actual_delivery[i] - expected_delivery[i]).days for i in range(n_records)]

# Generate delivery status
statuses = []
for delay in delay_days:
    if delay == 0:
        statuses.append('On Time')
    elif delay <= 2:
        statuses.append('Slightly Delayed')
    else:
        statuses.append('Severely Delayed')

# Generate customer satisfaction (affected by delays)
satisfaction_scores = []
for delay in delay_days:
    if delay == 0:
        score = np.random.choice([4, 5], p=[0.3, 0.7])
    elif delay <= 2:
        score = np.random.choice([3, 4], p=[0.6, 0.4])
    else:
        score = np.random.choice([1, 2, 3], p=[0.4, 0.4, 0.2])
    satisfaction_scores.append(score)

# Generate delivery zones
zones = np.random.choice(['Zone A', 'Zone B', 'Zone C', 'Zone D'], n_records, p=[0.3, 0.25, 0.25, 0.2])

# Generate distance (km)
distances = np.random.randint(5, 150, n_records)

# Generate traffic conditions
traffic_conditions = np.random.choice(['Low', 'Medium', 'High'], n_records, p=[0.3, 0.4, 0.3])

# Create delivery tracking dataframe
delivery_df = pd.DataFrame({
    'Order_ID': order_ids,
    'Order_Date': [d.strftime('%Y-%m-%d') for d in order_dates],
    'Expected_Delivery_Date': [d.strftime('%Y-%m-%d') for d in expected_delivery],
    'Actual_Delivery_Date': [d.strftime('%Y-%m-%d') for d in actual_delivery],
    'Delay_Days': delay_days,
    'Delivery_Status': statuses,
    'Customer_Satisfaction': satisfaction_scores,
    'Delivery_Zone': zones,
    'Distance_KM': distances,
    'Traffic_Condition': traffic_conditions
})

# Save to CSV
delivery_df.to_csv('delivery_tracking_data.csv', index=False)

print("Delivery Tracking Dataset Created!")
print(f"\nShape: {delivery_df.shape}")
print(f"\nFirst 10 rows:")
print(delivery_df.head(10))
print(f"\nDelay Statistics:")
print(delivery_df['Delivery_Status'].value_counts())
print(f"\nAverage Satisfaction by Status:")
print(delivery_df.groupby('Delivery_Status')['Customer_Satisfaction'].mean())
