import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

#each row will be a different length of mortgage term.
# The different value property prices will be stored in separate variable
#assuming 850 for rental income

#taking these values straight fro the spreadsheet
house_80_k_mortgage_rates = np.array([
    [607, 404, 202, 80, 0], #10 year term
    [443, 295, 147, 59, 0], #15 year term
    [363, 242, 121, 48, 0], #20 year term
], dtype=int)

house_120_k_mortgage_rates = np.array([
    [911, 607, 303, 121, 0], #10 year term
    [665, 443, 221, 88, 0], #15 year term
    [545, 363, 181, 72, 0], #20 year term
], dtype=int)

house_80_k_deposits = np.array(
    [20000, 40000, 60000, 72000, 80000]
    , dtype=int)

house_120_k_deposits = np.array(
    [30000, 60000, 90000, 108000, 120000]
    , dtype=int)

capital = 200000

rent_80k = 850 #based on £80,000 property
rent_120k = 1050 #based on £120,000 property

def calculate_number_of_properties():
    no_of_props_80k = np.floor(capital / house_80_k_deposits)
    no_of_props_120k = np.floor(capital / house_120_k_deposits)
    return no_of_props_80k, no_of_props_120k

def calculate_monthly_profit(no_of_props_80k, no_of_props_120k):
    profits_80_k = np.round(no_of_props_80k * (rent_80k-house_80_k_mortgage_rates), decimals=0)
    profits_120_k = np.round(no_of_props_120k * (rent_120k-house_120_k_mortgage_rates), decimals=0)

    return profits_80_k, profits_120_k

def calculate_yield(monthly_profit_80k, monthly_profit_120k, no_of_props_80k, no_of_props_120k):
    deposits_80k = np.multiply(np.array([0.25, 0.5, 0.75, 0.9, 1]), 80000)
    initial_investment = no_of_props_80k * deposits_80k #no. of houses * the down payment put down for each of them
    yield_80k = np.multiply(np.round(np.multiply(monthly_profit_80k, 12) / initial_investment, decimals=3), 100)

    deposits_120k = np.multiply(np.array([0.25, 0.5, 0.75, 0.9, 1]), 120000)
    initial_investment = no_of_props_120k * deposits_120k
    yield_120k = np.multiply(np.round(np.multiply(monthly_profit_120k, 12) / initial_investment, decimals=3), 100)

    return yield_80k, yield_120k

no_of_props_80k, no_of_props_120k = calculate_number_of_properties()
profits_80k, profits_120k = calculate_monthly_profit(no_of_props_80k, no_of_props_120k)
yield_80k, yield_120k = calculate_yield(profits_80k, profits_120k, no_of_props_80k, no_of_props_120k)

rents = [rent_80k, rent_120k]
no_of_props = [no_of_props_80k, no_of_props_120k]
profits = [profits_80k, profits_120k]
yields = [yield_80k, yield_120k]
index = 0
for buy_price in [profits_80k, profits_120k]:
    for profit_row in range(buy_price.shape[0]):
        for profit_col in range(profits_80k.shape[1]):
            match profit_row:
                case 0:
                    term = 10
                case 1:
                    term = 15
                case 2:
                    term = 20


            match profit_col:
                case 0:
                    deposit_perc = 25
                case 1:
                    deposit_perc = 50
                case 2:
                    deposit_perc = 75
                case 3:
                    deposit_perc = 90
                case 4:
                    deposit_perc = 100


            print(f"Monthly profit coming in from using {deposit_perc}% deposit on {no_of_props[index][profit_col]} properties for a {term} year long term, assuming 4% interest and £{rents[index]} rent pcm will be {profits[index][profit_row, profit_col]}. This produces a yield per annum of {yields[index][profit_row, profit_col]}%")
    index += 1

incrementer = 0
print("               Deposit (%)             ")
print("25%  |   50%  |   75%  |   90%  |  100%")
for profit in profits_80k:
    print(f"Term: {10+incrementer*5} years")
    incrementer += 1
    print(profit)

def calculate_30yr_projection(terms=3, deposits=5):
    #applied on a monthly basis
    #only on outstanding amount which will decrease as more is paid off
    #percentage we use is the interest rate divided by 12
    month = 0 #current month, will be incremented

    interest_percentage = 0.04 / 12
    elevated_interest_rate = 0.065/12

    outstanding_mortgage_value = np.zeros((terms, deposits, 30*12))#dimensions term x deposit % x time (20 years)

    #apply up front payments at timestep 0
    deposits_80k = np.multiply(np.array([0.25, 0.5, 0.75, 0.9, 1]), 80000)
    outstanding_mortgage_value[:, :, 0] = no_of_props_80k * (80000 - deposits_80k)

    #set up array to store mortgage rates up until their term
    monthly_profits = np.zeros_like(outstanding_mortgage_value)
    monthly_profits[0, :, 0:10*12] = np.multiply(house_80_k_mortgage_rates[0, :], -1).reshape(5,1) #makes mortgage repayments for the 10 year term present, afterwards, no mortgage paid
    monthly_profits[1, :, 0:15*12] = np.multiply(house_80_k_mortgage_rates[1, :], -1).reshape(5,1)
    monthly_profits[2, :, 0:20*12] = np.multiply(house_80_k_mortgage_rates[2, :], -1).reshape(5,1)
    monthly_profits += 850 * no_of_props_80k.reshape(5,1)

    # overall_profits = np.multiply(np.copy(outstanding_mortgage_value), -1) #capital expenditure we'll consider as initial loss
    overall_profits = np.zeros_like(outstanding_mortgage_value)
    for month in range(30*12): #20 year term
        print(f"Working on month {month}")
        if month > 0:
            outstanding_mortgage_value[:, :, month] = calculate_monthly_delta(outstanding_mortgage_value[:, :, month-1], interest_percentage, house_80_k_mortgage_rates*no_of_props_80k, month)
            overall_profits[:, :, month] += monthly_profits[:, :, month] + overall_profits[:, :, month-1]

    plt.figure(figsize=(10,6))
    months = np.arange(360)
    all_terms = [10, 15, 20]
    all_deps = [0.25, 0.5, 0.75, 0.9, 1]
    for term_idx in range(terms):
        for dep_idx in range(deposits):
            match all_terms[term_idx]:
                case 10:
                    term_linestyle = ":"
                case 15:
                    term_linestyle = "--"
                case 20:
                    term_linestyle = "-"

            match all_deps[dep_idx]:
                case 0.25:
                    dep_color = "blue"
                case 0.5:
                    dep_color = "red"
                case 0.75:
                    dep_color = "green"
                case 0.9:
                    dep_color = "pink"
                case 1:
                    dep_color = "aqua"
            plt.plot(months,
                     # outstanding_mortgage_value[term_idx, dep_idx, :],
                     overall_profits[term_idx, dep_idx, :],
                     label=f"Term {all_terms[term_idx]}, Deposit {all_deps[dep_idx]}",
                     color=dep_color, linestyle=term_linestyle)

    plt.xlabel("Month")
    # plt.ylabel("Outstanding Mortgage Value")
    # plt.title("Mortgage Value Over Time")
    plt.ylabel("Profit")
    plt.title("Profit Trajectory")
    plt.legend()
    plt.grid(True)
    plt.show()
    

def calculate_monthly_delta(outstanding_mortgage_amount_from_last_month, interest_rate, monthly_repayments, month):
    monthly_interest = outstanding_mortgage_amount_from_last_month * interest_rate
    new_outstanding_balance_after_interest = outstanding_mortgage_amount_from_last_month - (monthly_repayments - monthly_interest) #calculates new oustanding balance
    return new_outstanding_balance_after_interest

def calculate_profits_after_term_length_complete():
    #calculate outgoings and incomings for end of the term
    term_years = np.array([10, 15, 20])
    reshaped_term_years = term_years.reshape(3,1)

    #expenditure
    expenditure = house_80_k_mortgage_rates * no_of_props_80k * reshaped_term_years

    #incomings
    incomings = profits_80k * reshaped_term_years

    #net profit/loss
    net = incomings - expenditure
    print("--------------------******************-----------------------")
    print(net)
    print(net.shape)

    #want to have a realised return to include the value of the asset as well, this will stack an additional bar ontop of net return
    asset_value = no_of_props_80k * 80000
    print(f"asset_value={asset_value}")

    bar_heights = net.flatten() #for plotting
    all_terms = [10, 15, 20]
    all_deps = [0.25, 0.5, 0.75, 0.9, 1]
    plt.figure(figsize=(10,6))
    colors = []
    labels = [f"{all_terms[t]}yr, {all_deps[d]*100:.0f}%"
              for t in range(len(all_terms))
              for d in range(len(all_deps))]

    for term_idx in range(len(all_terms)):
        for dep_idx in range(len(all_deps)):
            match all_deps[dep_idx]:
                case 0.25:
                    colors.append("blue")
                case 0.5:
                    colors.append("red")
                case 0.75:
                    colors.append("green")
                case 0.9:
                    colors.append("pink")
                case 1:
                    colors.append("aqua")

    terms_list = [10, 15, 20]
    deps_list = [0.25, 0.5, 0.75, 0.9, 1]

    # Parameters
    n_terms = len(terms_list)
    n_deps = len(deps_list)
    bar_width = 0.15
    group_spacing = 0.5
    colors = ["blue", "red", "green", "pink", "aqua"]

    # X positions for each group
    group_positions = np.arange(n_terms) * (n_deps * bar_width + group_spacing)

    plt.figure(figsize=(12,6))

    # Plot each bar in the group
    for dep_idx in range(n_deps):
        x_positions = group_positions + dep_idx * bar_width
        plt.bar(x_positions, net[:, dep_idx], width=bar_width, label=f"{deps_list[dep_idx]*100:.0f}% dep", color=colors[dep_idx])
        plt.bar(x_positions, asset_value[dep_idx], width=bar_width, bottom=net[:, dep_idx], color=colors[dep_idx], alpha=0.6, label='Part B' if dep_idx==0 else "")
    # Label x-axis with term groups centered
    plt.xticks(group_positions + (n_deps-1)*bar_width/2, [f"{t}yr" for t in terms_list])

    # plt.bar(x=labels, height=bar_heights, color=colors)

    plt.xlabel("Term/Deposit Combos")
    plt.ylabel("Net Profits/Losses")
    plt.title("Net Profit/Loss for Different Term and Deposit Combinations")
    legend_elements = [
        Patch(facecolor='blue', label='25% deposit'),
        Patch(facecolor='red', label='50% deposit'),
        Patch(facecolor='green', label='75% deposit'),
        Patch(facecolor='pink', label='90% deposit'),
        Patch(facecolor='aqua', label='100% deposit')
    ]
    plt.legend(handles=legend_elements)
    plt.grid(True)
    plt.show()


def calculate_profits_over_any_term(years):
    #calculate outgoings and incomings for end of the term
    term_years = np.array([10, 15, 20])
    reshaped_term_years = term_years.reshape(3,1)
    plot_term = np.array([years]*3)
    reshaped_plot_term = plot_term.reshape(3,1)

    #expenditure
    expenditure = house_80_k_mortgage_rates * no_of_props_80k * reshaped_term_years

    #incomings
    incomings = profits_80k * reshaped_plot_term

    #net profit/loss
    net = incomings - expenditure
    print("--------------------******************-----------------------")
    print(net)
    print(net.shape)

    bar_heights = net.flatten() #for plotting
    all_terms = [10, 15, 20]
    all_deps = [0.25, 0.5, 0.75, 0.9, 1]
    plt.figure(figsize=(10,6))
    colors = []
    labels = [f"{all_terms[t]}yr, {all_deps[d]*100:.0f}%"
              for t in range(len(all_terms))
              for d in range(len(all_deps))]

    for term_idx in range(len(all_terms)):
        for dep_idx in range(len(all_deps)):
            match all_deps[dep_idx]:
                case 0.25:
                    colors.append("blue")
                case 0.5:
                    colors.append("red")
                case 0.75:
                    colors.append("green")
                case 0.9:
                    colors.append("pink")
                case 1:
                    colors.append("aqua")

    terms_list = [10, 15, 20]
    deps_list = [0.1, 0.2, 0.25, 0.3, 0.4]

    # Parameters
    n_terms = len(terms_list)
    n_deps = len(deps_list)
    bar_width = 0.15
    group_spacing = 0.5
    colors = ["blue", "red", "green", "pink", "aqua"]

    # X positions for each group
    group_positions = np.arange(n_terms) * (n_deps * bar_width + group_spacing)

    plt.figure(figsize=(12,6))

    # Plot each bar in the group
    for dep_idx in range(n_deps):
        x_positions = group_positions + dep_idx * bar_width
        plt.bar(x_positions, net[:, dep_idx], width=bar_width, label=f"{deps_list[dep_idx]*100:.0f}% dep", color=colors[dep_idx])

    # Label x-axis with term groups centered
    plt.xticks(group_positions + (n_deps-1)*bar_width/2, [f"{t}yr" for t in terms_list])

    # plt.bar(x=labels, height=bar_heights, color=colors)

    plt.xlabel("Term/Deposit Combos")
    plt.ylabel("Net Profits/Losses")
    plt.title("Net Profit/Loss for Different Term and Deposit Combinations Over 30 Years")
    legend_elements = [
        Patch(facecolor='blue', label='25% deposit'),
        Patch(facecolor='red', label='50% deposit'),
        Patch(facecolor='green', label='75% deposit'),
        Patch(facecolor='pink', label='90% deposit'),
        Patch(facecolor='aqua', label='100% deposit')
    ]
    plt.legend(handles=legend_elements)
    plt.grid(True)
    plt.show()


calculate_30yr_projection()
calculate_profits_after_term_length_complete()
calculate_profits_over_any_term(30)
