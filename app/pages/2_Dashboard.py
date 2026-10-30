## Top: KPI Cards
#Include total hours worked this month, Billable % (%), average customer rating, and number of employees. 
#Indicate the statistical period next to each card to avoid confusion between "this month" and other time ranges.

# First Row: Productivity
# - Monthly hours worked by department: Retain the line chart from the plan; if there are many departments, the chart will appear crowded. Add a department filter or display key departments first.
# - Billable % (%) by country: Use a bar chart sorted proportionally. This is better than a map for comparing billable percentages between countries and easily shows differences. 
# Note that both employee numbers and hours should be displayed to avoid misinterpretations due to the proportions of small sample countries.
# 
# Second Row: Customer Engagement
# - Customers with the highest hours worked: Horizontal bar chart showing the top 10.
# - Average customer rating: Bar chart, sorted by rating.
# - Customer hours and average rating: Scatter plot, horizontal axis: total hours worked; vertical axis: average rating; used to observe the rating situation of large customers. 
# Ideally, only display customers with both hours and ratings, and summarize the two types of data separately before merging them. Third Row: Qualifications and Actions
# 
# - Bonus Qualifications: A table listing employees, semi-annual billable hours, performance ratings, departments, and eligibility; 
# a bar chart can be used to summarize the number of eligible employees in each department.
# 
# - Promotion Qualifications: A filterable table listing eligible employees and 
# their current job levels is more convenient for practical viewing than a single chart.
# 
# Should a Country Map be Included?
# It can serve as a supplementary overview: Map coloring indicates the percentage of employees from each country, with hovering to display the number and percentage. 
# However, the country metric in this plan is Billable % by employee country, which measures the billable percentage of employee hours from each country, not the percentage of employees from that country. 
# If you want to answer "Which countries do employees come from?", you can create a separate bar chart with numbers by country; if the data in "country" actually refers to office location, the title should also be "Employee Office Location Distribution" to avoid implying employee nationality.