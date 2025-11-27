

def execute_GoNEXUS_insurance_run(path_base_results, trigger, deductible_franchise, premium_coefficient, losses):
    
    import numpy as np
    import pandas as pd
    
    folder_name = 'IEE0' + str(int(np.round(trigger*100,0))) + '_DF' + str(int(np.round(deductible_franchise*100,0))) + '_PC' + str(int(np.round(premium_coefficient*100,0))) + '_PL' + str(int(np.round(losses*100,0)))

    climate_models = ['GFDL_ESM4', 'IPSL_CM6A', 'MPI_ESM1_2_HR', 'MRI_ESM2_0', 'UKESM1_0_11']   
    ssps = ['ssp126', 'ssp370', 'ssp585']
    
    demands = ['Jucar_Turia', 'Escalona', 'Acequia Real', 'Sueca', 'Cuatro Pueblos', 'Cullera']
    surfaces = [20035, 4028, 11352, 1300, 559, 1522]
    
    citrus_reference_production = 25 # ton/ha
    premiums = [premium_coefficient * 292, premium_coefficient * 542, premium_coefficient * 947] # €/ha*year
    
    years = list(range(2015,2070))
    
    farmer_current_benefits = pd.DataFrame()
    farmer_total_benefits = pd.DataFrame()
    farmer_change_benefits = pd.DataFrame()
    insurance_company_benefits = pd.DataFrame()
    
    executed = 0
    
    farmer_current_benefits['Year'] = years
    farmer_total_benefits['Year'] = years
    farmer_change_benefits['Year'] = years
    insurance_company_benefits['Year'] = years
    
    CV_change = [0, 0]
    farmer_average_benefit_change = [0, 0]
    insurance_benefits = [0, 0]
    evaluation = [0, 0]
    
    for climate_model in climate_models:
        
        for ssp in ssps:
            
            summary_of_results = pd.DataFrame(index = [0,1])
            
            summary_of_results['ssp'] = ssp
            summary_of_results['model'] = climate_model
            summary_of_results['period'] = ['2015-2040', '2041-2070']
          
            results_file = 'Resultados_' + climate_model + '_' + ssp + '.xlsm'   
            CAPRI_file = 'CAPRI_annual_data_' + ssp + '.xlsm'
          
            IEE_dataframe = pd.read_excel(path_base_results + climate_model + '\\' + results_file, sheet_name = 'Water_3', usecols = 'A:C', index_col = None , header = 0, nrows = 55*12)  
            
            benefits_dataframe = pd.read_excel(path_base_results + climate_model + '\\' + results_file, sheet_name = 'Food', usecols = 'U:AE', index_col = None , header = 0, nrows = 55)        
            pumping_costs_dataframe = pd.read_excel(path_base_results + climate_model + '\\' + results_file, sheet_name = 'Energy', usecols = 'AI:AM', index_col = None , header = 0, nrows = 55)    
    
            crop_prices_dataframe = pd.read_excel(path_base_results + CAPRI_file, sheet_name = 'Crop_prices', usecols = 'N:N', index_col = None , header = 0, nrows = 55)
            
            citrus_prices = crop_prices_dataframe['citrus'].values
    
            dates_IEE = IEE_dataframe['Date'].values
            IEE_values = IEE_dataframe['IEE'].values
            months_IEE = [x.astype('datetime64[M]').astype(int) % 12 + 1 for x in dates_IEE]
            
            IEE_october = []
            
            IEE_april = []
            
            for stage in range(len(IEE_values)):
                
                # Insurance payments
                
                if months_IEE[stage] == 10:
                    
                    IEE_october.append(IEE_values[stage])
                                   
                elif months_IEE[stage] == 4:
                    
                    IEE_april.append(IEE_values[stage])
                    
            farmer_current_benefits['IEE_october_end'] = IEE_october 
            farmer_current_benefits['IEE_april_end'] = IEE_april   
    
            farmer_total_benefits['IEE_october_end'] = IEE_october 
            farmer_total_benefits['IEE_april_end'] = IEE_april   
            
            farmer_change_benefits['IEE_october_end'] = IEE_october 
            farmer_change_benefits['IEE_april_end'] = IEE_april   
            
            insurance_company_benefits['IEE_october_end'] = IEE_october 
            insurance_company_benefits['IEE_april_end'] = IEE_april
            
            for demand_number in range(len(demands)):
               
                demand = demands[demand_number]
    
                if demand == 'Jucar_Turia':
                    
                    current_benefits = benefits_dataframe[demand].values + pumping_costs_dataframe['ENG_2_CJT_energycost'].values
                    
                else:
                    
                    current_benefits = benefits_dataframe[demand].values #M€
                 
                current_area = surfaces[demand_number] # ha
                
                total_benefits_farmers = []
    
                change_in_benefits_farmers = []
                
                benefits_insurance_company = []
    
                current_year = 0
    
                # Insurance calculations
                
                for stage in range(len(IEE_values)):
                    
                    # Insurance payments
                    
                    if months_IEE[stage] == 10:
                        
                        # Calculate the cost associated to the insurance
                        
                        if IEE_values[stage] >= 0.50: # Normality
                        
                            insurance_cost = current_area * premiums[0] / 1000000
                        
                        elif IEE_values[stage] >= 0.30: # Prealert
                               
                            insurance_cost = current_area * premiums[1] / 1000000
                        
                        elif IEE_values[stage] >= 0.15: # Alert
                        
                            insurance_cost = current_area * premiums[1] / 1000000
                
                        else: # Emergency
                            
                            insurance_cost = current_area * premiums[2] / 1000000
                
                    # Calculation of index trigger
                            
                    if months_IEE[stage] == 4:
                            
                        if IEE_values[stage] < trigger:
                        
                            trigger_on = 1
                            
                        else:
                            
                            trigger_on = 0
                            
                    if months_IEE[stage] == 9:
                        
                        # Insurance does not activate
                        
                        if trigger_on == 0:
                            
                            farmers_insurance_payment = 0
                            
                            total_benefits_farmers.append(benefits_dataframe[demand].values[current_year] - insurance_cost)
                            
                            change_in_benefits_farmers.append(farmers_insurance_payment - insurance_cost)
                            
                            benefits_insurance_company.append(insurance_cost)
                                        
                            current_year += 1
                            
                        # Insurance activates
                            
                        elif trigger_on == 1:
                            
                            franchise_limit = (1 - deductible_franchise) * (citrus_reference_production * current_area * citrus_prices[current_year]/1000000)
    
                            if current_benefits[current_year] >= franchise_limit:
                                
                                farmers_insurance_payment = 0
                                
                            else:
                            
                                farmers_insurance_payment = (citrus_reference_production * current_area * citrus_prices[current_year]/1000000) - current_benefits[current_year] - (deductible_franchise * citrus_reference_production * current_area * citrus_prices[current_year]/1000000)
    
                            total_benefits_farmers.append(benefits_dataframe[demand].values[current_year] - insurance_cost + farmers_insurance_payment)
                            
                            change_in_benefits_farmers.append(farmers_insurance_payment - insurance_cost)
                            
                            benefits_insurance_company.append(insurance_cost - farmers_insurance_payment) 
                            
                            current_year += 1
                            
                farmer_current_benefits[demand] = benefits_dataframe[demand].values            
                farmer_total_benefits[demand] = total_benefits_farmers
                farmer_change_benefits[demand] = change_in_benefits_farmers
                insurance_company_benefits[demand] = benefits_insurance_company
    
                # Summary of results per demand
                
                CV_change[0] = (np.std(benefits_dataframe[demand].values[0:27]) / np.mean(benefits_dataframe[demand].values[0:27])) - (np.std(total_benefits_farmers[0:27]) / np.mean(total_benefits_farmers[0:27]))
                farmer_average_benefit_change[0] = (np.mean(total_benefits_farmers[0:27]) - np.mean(benefits_dataframe[demand].values[0:27])) / np.mean(benefits_dataframe[demand].values[0:27])                
                insurance_benefits[0] = np.mean(benefits_insurance_company[0:27])
                
                if CV_change[0] > 0 and farmer_average_benefit_change[0] >= -losses and insurance_benefits[0] > 0:               
                               
                    evaluation[0] = 'Suitable'
                    
                elif CV_change[0] < 0 or farmer_average_benefit_change[0] <= -losses:
                    
                    evaluation[0] = 'Not purchased by farmers'
                                    
                elif farmer_average_benefit_change[0] <= losses:
                    
                    evaluation[0] = 'Not offered by insurance company'                    
                    
                else:
                    
                    evaluation[0] = 'Unsuitable'                                        
                                    
                CV_change[1] = (np.std(benefits_dataframe[demand].values[27:]) / np.mean(benefits_dataframe[demand].values[27:])) - (np.std(total_benefits_farmers[27:]) / np.mean(total_benefits_farmers[27:]))
                farmer_average_benefit_change[1] = (np.mean(total_benefits_farmers[27:]) - np.mean(benefits_dataframe[demand].values[27:])) / np.mean(benefits_dataframe[demand].values[27:])
                insurance_benefits[1] = np.mean(benefits_insurance_company[27:])
                
                if CV_change[1] > 0 and farmer_average_benefit_change[1] >= -losses and insurance_benefits[1] > 0:               
                               
                    evaluation[1] = 'Suitable'
                    
                elif CV_change[1] < 0 or farmer_average_benefit_change[1] <= -losses:
                    
                    evaluation[1] = 'Not purchased by farmers'
                                    
                elif farmer_average_benefit_change[1] <= losses:
                    
                    evaluation[1] = 'Not offered by insurance company'                    
                    
                else:
                    
                    evaluation[1] = 'Unsuitable'                        
                   
                summary_of_results.insert(loc = 3 + 4*demand_number, column = 'CV_' + demand, value = CV_change)
                summary_of_results.insert(loc = 4 + 4*demand_number, column = 'Farmers_benefits_percentage_' + demand, value = farmer_average_benefit_change)
                summary_of_results.insert(loc = 5 + 4*demand_number, column = 'Insurance_benefits_' + demand, value = insurance_benefits)
                summary_of_results.insert(loc = 6 + 4*demand_number, column = 'Evaluation_' + demand, value = evaluation)

            # Add all the traditional demands and perform a global calculation
            
            traditional_demands_current_benefits = farmer_current_benefits[['Escalona', 'Acequia Real', 'Sueca', 'Cuatro Pueblos', 'Cullera']].to_numpy()
            farmer_current_benefits['Traditional'] = np.sum(traditional_demands_current_benefits, axis = 1)

            traditional_demands_total_benefits = farmer_total_benefits[['Escalona', 'Acequia Real', 'Sueca', 'Cuatro Pueblos', 'Cullera']].to_numpy()
            farmer_total_benefits['Traditional'] = np.sum(traditional_demands_total_benefits, axis = 1)

            traditional_demands_change_benefits = farmer_change_benefits[['Escalona', 'Acequia Real', 'Sueca', 'Cuatro Pueblos', 'Cullera']].to_numpy()
            farmer_change_benefits['Traditional'] = np.sum(traditional_demands_change_benefits, axis = 1)

            traditional_insurance_company_benefits = insurance_company_benefits[['Escalona', 'Acequia Real', 'Sueca', 'Cuatro Pueblos', 'Cullera']].to_numpy()
            insurance_company_benefits['Traditional'] = np.sum(traditional_insurance_company_benefits, axis = 1)
                 
            CV_change[0] = (np.std(farmer_current_benefits['Traditional'].values[0:27]) / np.mean(farmer_current_benefits['Traditional'].values[0:27])) - (np.std(farmer_total_benefits['Traditional'].values[0:27]) / np.mean(farmer_total_benefits['Traditional'].values[0:27]))
            farmer_average_benefit_change[0] = (np.mean(farmer_total_benefits['Traditional'].values[0:27]) - np.mean(farmer_current_benefits['Traditional'].values[0:27])) / np.mean(farmer_current_benefits['Traditional'].values[0:27]) 
            insurance_benefits[0] = np.mean(insurance_company_benefits['Traditional'].values[0:27])
            
            if CV_change[0] > 0 and farmer_average_benefit_change[0] >= -losses and insurance_benefits[0] > 0:               
                           
                evaluation[0] = 'Suitable'
                
            elif CV_change[0] < 0 or farmer_average_benefit_change[0] <= -losses:
                
                evaluation[0] = 'Not purchased by farmers'
                                
            elif farmer_average_benefit_change[0] <= losses:
                
                evaluation[0] = 'Not offered by insurance company'                    
                
            else:
                
                evaluation[0] = 'Unsuitable'     
                                
            CV_change[1] = (np.std(farmer_current_benefits['Traditional'].values[27:]) / np.mean(farmer_current_benefits['Traditional'].values[27:])) - (np.std(farmer_total_benefits['Traditional'].values[27:]) / np.mean(farmer_total_benefits['Traditional'].values[27:]))
            farmer_average_benefit_change[1] = (np.mean(farmer_total_benefits['Traditional'].values[27:]) - np.mean(farmer_current_benefits['Traditional'].values[27:])) / np.mean(farmer_current_benefits['Traditional'].values[27:])
            insurance_benefits[1] = np.mean(insurance_company_benefits['Traditional'].values[27:])
            
            if CV_change[1] > 0 and farmer_average_benefit_change[1] >= -losses and insurance_benefits[1] > 0:               
                           
                evaluation[1] = 'Suitable'
                
            elif CV_change[1] < 0 or farmer_average_benefit_change[1] <= -losses:
                
                evaluation[1] = 'Not purchased by farmers'
                                
            elif farmer_average_benefit_change[1] <= losses:
                
                evaluation[1] = 'Not offered by insurance company'                    
                
            else:
                
                evaluation[1] = 'Unsuitable'                
                          
            summary_of_results.insert(loc = 3 + 4*len(demands), column = 'CV_Traditionals', value = CV_change)
            summary_of_results.insert(loc = 4 + 4*len(demands), column = 'Farmers_benefits_percentage_Traditionals', value = farmer_average_benefit_change)
            summary_of_results.insert(loc = 5 + 4*len(demands), column = 'Insurance_benefits_Traditionals', value = insurance_benefits)
            summary_of_results.insert(loc = 6 + 4*len(demands), column = 'Evaluation_Traditionals', value = evaluation)

            if executed == 0:
                
                final_summary = summary_of_results
                
                executed = 1
                
            else:
                
                final_summary = pd.concat([final_summary, summary_of_results])
                
            with pd.ExcelWriter(path_base_results + folder_name + '\\' + 'Insurance_results_' + climate_model + '_' + ssp + '.xlsx') as writer:  
    
                farmer_current_benefits.to_excel(writer, sheet_name = 'Farmer_original_benefits')            
                farmer_total_benefits.to_excel(writer, sheet_name = 'Farmer_updated_benefits')
                farmer_change_benefits.to_excel(writer, sheet_name = 'Farmer_change_in_benefits')
                insurance_company_benefits.to_excel(writer, sheet_name = 'Insurance_company_benefits')
                    
    with pd.ExcelWriter(path_base_results + folder_name + '\\' + 'Insurance_summary.xlsx') as writer2:  

        final_summary.to_excel(writer2, sheet_name = 'Summary')     
        
        
def plot_insurance_performance_per_premium_value(directory, triggers, franchises, premium_values, cmaps , losses):
    
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    from collections import Counter
    import sys
    import numpy as np
    import pandas as pd
    
    ssps = ['ssp126', 'ssp370', 'ssp585']
    periods = ['2015-2040', '2041-2070']
    
    demands = ['Traditionals', 'Jucar_Turia']
    demands_plot = ['Surface demand', 'Mixed demand']
    insurance_type = ['private', 'public']
    insurance_type_plot = ['Private \n insurance', 'Public \n insurance']
   
    fig, axs = plt.subplots(6, 4, figsize = [11,12], constrained_layout = True)

    for row in range(6):

        current_ssp = ssps[int(np.floor(row/2))]        
        current_period = periods[int(row%2)]
                    
        for column in range(4):
            
            current_demand = demands[int(np.floor(column/2))]   
            current_type = insurance_type[int(column%2)]
            
            current_demand_plot = demands_plot[int(np.floor(column/2))]   
            current_type_plot = insurance_type_plot[int(column%2)]

            if column == 0:
              
                if row%2 == 0:
                
                    fig.text(-0.04, 1- row/6 -0.20, current_ssp, fontsize = 20, weight = 'bold', rotation = 'vertical')

            if row == 0:
                
                if column%2 == 0:
                
                    fig.text(column/4 + 0.19, 1.01, current_demand_plot, fontsize = 20, weight = 'bold', rotation = 'horizontal')
                    
                axs[row, column].set_title(current_type_plot + '\n', fontsize = 16, weight = 'normal')
                    
            elif row == 5:
                
                axs[row, column].set_xlabel('Trigger', fontsize = 10)
                
            if column == 0:
                
                axs[row, column].set_ylabel(current_period +'\n', fontsize = 16, weight = 'normal')
                
            elif column == 3:
                
                ax2 = axs[row, column].twinx()
                
                ax2.tick_params(right = False , labelright = False) 
                
                ax2.set_ylabel('Deductible franchise', fontsize = 10)

            for premium_coeff in range(len(premium_values)):
                
                premium_value = premium_values[premium_coeff]
                
                color_map = cmaps[premium_coeff]
                                                                
                z = np.zeros((len(triggers),len(franchises)))
       
                for trig in range(len(triggers)):
                    
                    trigger_value = triggers[trig]
                        
                    for fran in range(len(franchises)):
                        
                        franchise_value = franchises[fran]
                        
                        folder_name = 'IEE0' + str(int(np.round(trigger_value*100,0))) + '_DF' + str(int(np.round(franchise_value*100,0))) + '_PC' + str(int(np.round(premium_value*100,0))) + '_PL' + str(int(np.round(losses*100,0)))
                        
                        summary_dataframe_all = pd.read_excel(directory + folder_name + '\\' + 'Insurance_summary.xlsx', sheet_name = 'Summary', usecols = 'B:AF', index_col = None , header = 0, nrows = 30)
    
                        summary_dataframe_ssp_period = summary_dataframe_all.loc[(summary_dataframe_all['ssp'] == current_ssp) & (summary_dataframe_all['period'] == current_period)]
                        
                        suitability_column = summary_dataframe_ssp_period['Evaluation_' + current_demand].values.tolist()
                        
                        suitability_counter = Counter(suitability_column)
                        
                        if current_type == 'private':
                            
                            z[trig, fran] = suitability_counter['Suitable'] / len(suitability_column)
                            
                        elif current_type == 'public':          
                            
                            z[trig, fran] = (suitability_counter['Suitable'] + suitability_counter['Not offered by insurance company']) / len(suitability_column)
                            
                        else:
                            
                            sys.exit('wrong sector name')
                          
                X, Y = np.meshgrid(franchises, triggers) 
                
                current_levels = np.linspace(0.50, 1.00, 2)
    
                axs[row, column].contourf(Y, X ,z, levels = current_levels, colors = [color_map], alpha = 0.20)
                axs[row, column].contour(Y, X ,z, levels = current_levels, colors = [color_map], alpha = 0.40, linewidths = 1)
                    
                if current_demand == 'Traditionals':
                    
                    axs[row, column].scatter(0.20, 0.30, marker = 'x', s = 70, color = 'black', linewidths = 3)
                    
                elif current_demand == 'Jucar_Turia':

                    axs[row, column].scatter(0.20, 0.35, marker = 'x', s = 70, color = 'black', linewidths = 3)

            axs[row, column].set_xlim(0.05, 0.45)
            axs[row, column].set_xticks([0.05, 0.15, 0.25, 0.35, 0.45], labels=['0.05', '0.15', '0.25', '0.35', '0.45'], fontsize = 8)
       
            axs[row, column].set_ylim(0.00, 0.50)
            axs[row, column].set_yticks([0.00, 0.10, 0.20, 0.30, 0.40, 0.50], labels=['0.00', '0.10', '0.20', '0.30', '0.40', '0.50'], fontsize = 8)
    
    patches = list(range(len(premium_values)))
    
    for current_patch in range(len(premium_values)):
        
        current_label = str(int(np.round(premium_values[current_patch]*100,0))) + '%'
               
        patches[current_patch] = mpatches.Patch(color = cmaps[current_patch], label = current_label, alpha = 0.20)   
        
    # Add legend
        
    legend = fig.legend(title = 'Premium values', ncol = len(premium_values), loc = 8, bbox_to_anchor = (0.5, -0.05), handles = patches, title_fontsize = 16, fontsize = 12, frameon = True)


    legend.get_frame().set_edgecolor('black')
    legend.get_frame().set_linewidth(1)
    legend.get_frame().set_facecolor('white')

    fig.tight_layout() 
    
    
def plot_insurance_performance_for_chosen_premium(directory, triggers, franchises, premium_array, cmap , losses):
    
    import matplotlib.pyplot as plt
    import matplotlib.cm as cm
    import matplotlib as mpl
    from collections import Counter
    import sys
    import numpy as np
    import pandas as pd
    
    ssps = ['ssp126', 'ssp370', 'ssp585']
    periods = ['2015-2040', '2041-2070']
    
    demands = ['Traditionals', 'Jucar_Turia']
    demands_plot = ['Surface demand', 'Mixed demand']
    insurance_type = ['private', 'public']
    insurance_type_plot = ['Private \n insurance', 'Public \n insurance']
  
    fig, axs = plt.subplots(6, 4, figsize = [11,12], constrained_layout = True)
    
    for row in range(6):

        current_ssp = ssps[int(np.floor(row/2))]        
        current_period = periods[int(row%2)]
                    
        for column in range(4):
            
            current_demand = demands[int(np.floor(column/2))]   
            current_type = insurance_type[int(column%2)]
            
            current_demand_plot = demands_plot[int(np.floor(column/2))]   
            current_type_plot = insurance_type_plot[int(column%2)]
            
            current_premium = premium_array[row, column]

            if column == 0:
              
                if row%2 == 0:
                
                    fig.text(-0.04, 1- row/6 -0.20, current_ssp, fontsize = 20, weight = 'bold', rotation = 'vertical')

            if row == 0:
                
                if column%2 == 0:
                
                    fig.text(column/5 + 0.18, 1.01, current_demand_plot + ' demand', fontsize = 20, weight = 'bold', rotation = 'horizontal')
                    
                axs[row, column].set_title(current_type_plot + '\ninsurance', fontsize = 16, weight = 'normal')
                    
            elif row == 5:
                
                axs[row, column].set_xlabel('Trigger', fontsize = 10)
                
            if column == 0:
                
                axs[row, column].set_ylabel(current_period, fontsize = 16, weight = 'normal')
                
            elif column == 3:
                
                ax2 = axs[row, column].twinx()
                
                ax2.tick_params(right = False , labelright = False) 
                
                ax2.set_ylabel('\n Deductible franchise', fontsize = 10)
                            
            z = np.zeros((len(triggers),len(franchises)))
   
            for trig in range(len(triggers)):
                
                trigger_value = triggers[trig]
                    
                for fran in range(len(franchises)):
                    
                    franchise_value = franchises[fran]

                    folder_name = 'IEE0' + str(int(np.round(trigger_value*100,0))) + '_DF' + str(int(np.round(franchise_value*100,0))) + '_PC' + str(int(np.round(current_premium*100,0))) + '_PL' + str(int(np.round(losses*100,0)))
                    
                    summary_dataframe_all = pd.read_excel(directory + folder_name + '\\' + 'Insurance_summary.xlsx', sheet_name = 'Summary', usecols = 'B:AF', index_col = None , header = 0, nrows = 30)

                    summary_dataframe_ssp_period = summary_dataframe_all.loc[(summary_dataframe_all['ssp'] == current_ssp) & (summary_dataframe_all['period'] == current_period)]
                    
                    suitability_column = summary_dataframe_ssp_period['Evaluation_' + current_demand].values.tolist()
                    
                    suitability_counter = Counter(suitability_column)
                    
                    if current_type == 'private':
                        
                        z[trig, fran] = suitability_counter['Suitable'] / len(suitability_column)
                        
                    elif current_type == 'public':          
                        
                        z[trig, fran] = (suitability_counter['Suitable'] + suitability_counter['Not offered by insurance company']) / len(suitability_column)
                        
                    else:
                        
                        sys.exit('wrong sector name')
                      
            X, Y = np.meshgrid(franchises, triggers) 
            
            current_levels_contour = np.linspace(0.50, 1.00, 2)
            current_levels_contourf = np.linspace(0, 1.00, 11)

            axs[row, column].contourf(Y, X ,z, levels = current_levels_contourf, cmap = cmap, alpha = 1)
            axs[row, column].contour(Y, X ,z, levels = current_levels_contour, colors = ['black'], alpha = 1, linewidths = 1, linestyles = 'dashed')
                
            if current_demand == 'Traditionals':
                
                axs[row, column].scatter(0.20, 0.30, marker = 'x', s = 70, color = 'black', linewidths = 4)
                
            elif current_demand == 'Jucar_Turia':

                axs[row, column].scatter(0.20, 0.35, marker = 'x', s = 70, color = 'black', linewidths = 3)
 
            axs[row, column].set_xlim(0.05, 0.45)
            axs[row, column].set_xticks([0.05, 0.15, 0.25, 0.35, 0.45], labels=['0.05', '0.15', '0.25', '0.35', '0.45'], fontsize = 8)
            
            axs[row, column].set_ylim(0.00, 0.50)
            axs[row, column].set_yticks([0.00, 0.10, 0.20, 0.30, 0.40, 0.50], labels=['0.00', '0.10', '0.20', '0.30', '0.40', '0.50'], fontsize = 8)

    # Plot the legend
    
    norm = mpl.colors.Normalize(vmin=0, vmax=1, clip = False)
    
    colbar = fig.colorbar(cm.ScalarMappable(norm= norm, cmap=cmap), ax = axs.ravel().tolist(), location = 'right', ticks = [0,0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1.0], use_gridspec = True)

    colbar.set_label('Suitability (%)', fontsize = 12) 

            
def plot_change_in_payments(directory, triggers, franchises, premiums, losses):   
        
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    import numpy as np
    import pandas as pd
    
    ssps = ['ssp126', 'ssp370', 'ssp585']
    
    periods = ['2015-2040', '2041-2070']
    period_lists = [list(range(2015,2041)), list(range(2041,2071))]
    
    trigger_values_upper = [1.00, 0.50, 0.15]
    trigger_values_lower = [0.50, 0.15, 0.00]
    
    demands = ['Traditional', 'Jucar_Turia']
    demands_plot = ['Surface', 'Mixed']
    
    CC_models =  ['GFDL_ESM4', 'IPSL_CM6A', 'MPI_ESM1_2_HR', 'MRI_ESM2_0', 'UKESM1_0_11']
  
    fig, axs = plt.subplots(6, 4, figsize = [10,12])   
    
    for row in range(6):
        
        current_ssp = ssps[int(np.floor(row/2))]  
        current_period = period_lists[int(row%2)]
        current_period_text = periods[int(row%2)]
        
        ## Add percentage of payments
        
        payment_colors = ['green', 'red']
        
        for column in range(2):
            
            if row == 0:
                
                if column%2 == 0:
                
                    fig.text(column/4 + 0.05, 1.03, 'a', fontsize = 25, weight = 'bold', rotation = 'horizontal')
              
            current_demand = demands[column]  
            current_demand_plot = demands_plot[column]  
            
            if column == 0:

                axs[row, column].set_ylabel(current_period_text +'\n', fontsize = 16, weight = 'normal')
              
                if row%2 == 0:
                
                    fig.text(-0.05, 1- row/6 -0.19, current_ssp, fontsize = 20, weight = 'bold', rotation = 'vertical')

            if row == 0:
        
                fig.text(column/4 + 0.10, 1.00, current_demand_plot, fontsize = 16, weight = 'normal', rotation = 'horizontal')        
          
            for trigger_value in range(3):
                
                current_trigger_upper = trigger_values_upper[trigger_value]
                current_trigger_lower = trigger_values_lower[trigger_value]
              
                payment_time_series = []
                
                for CC_model in CC_models:
                
                    file_name = directory + 'IEE0' + str(int(np.round(triggers[row, column]*100,0))) + '_DF' + str(int(np.round(franchises[row, column]*100,0))) + '_PC' + str(int(np.round(premiums[row, column]*100,0))) + '_PL' + str(int(np.round(losses*100,0))) + '\\Insurance_results_' + CC_model + '_' + current_ssp + '.xlsx'
    
                    benefits_change = pd.read_excel(file_name, sheet_name = 'Farmer_change_in_benefits', usecols = 'B:K', index_col = None , header = 0, nrows = 55)
                    benefits_change_period = benefits_change.loc[benefits_change['Year'].isin(current_period)]
    
                    benefits_change_period_trigger = benefits_change_period.loc[(benefits_change_period['IEE_october_end'] <= current_trigger_upper) & (benefits_change_period['IEE_october_end'] > current_trigger_lower)][current_demand].values
    
                    payments = np.zeros(len(benefits_change_period_trigger))
                    
                    for benefit_value in range(len(benefits_change_period_trigger)):
                        
                        if benefits_change_period_trigger[benefit_value] > 0:
                        
                            payments[benefit_value] = 1
                            
                    payment_time_series += payments.tolist()
    
                sizes = np.zeros(2)
                    
                sizes[0] = sum(payment_time_series)/len(payment_time_series)
                sizes[1] = 1 - sizes[0]
                    
                axs[row, column].pie(sizes, colors = payment_colors, startangle = 90, frame = False, radius = 0.6 + 0.40*trigger_value, wedgeprops = dict(width = 0.30, edgecolor='black'))

                axs[row, column].set_aspect('equal')
                
                axs[row, column].tick_params(left = False, bottom = False, labelleft = False, labelbottom = False)

        # Add violins with change in benefits
        
        violin_colors = ['palegreen', 'wheat', 'salmon']
        average_colors = ['darkgreen', 'goldenrod', 'firebrick']
    
        for column in range(2,4):
            
            if row == 0:
                
                if column%2 == 0:
                
                    fig.text(column/4 + 0.05, 1.03, 'b', fontsize = 25, weight = 'bold', rotation = 'horizontal')
   
            
            current_demand = demands[column-2]  
            current_demand_plot = demands_plot[column-2]  

            if row == 0:
        
                fig.text(column/4 + 0.10, 1.00, current_demand_plot, fontsize = 16, weight = 'normal', rotation = 'horizontal')        

            violin_time_series = []
            
            violin_labels = []

            for trigger_value in range(3):
                
                current_trigger_upper = trigger_values_upper[trigger_value]
                current_trigger_lower = trigger_values_lower[trigger_value]
              
                current_violin = []
                
                for CC_model in CC_models:
                
                    file_name = directory + 'IEE0' + str(int(np.round(triggers[row, column-2]*100,0))) + '_DF' + str(int(np.round(franchises[row, column-2]*100,0))) + '_PC' + str(int(np.round(premiums[row, column-2]*100,0))) + '_PL' + str(int(np.round(losses*100,0))) + '\\Insurance_results_' + CC_model + '_' + current_ssp + '.xlsx'
    
                    benefits_change = pd.read_excel(file_name, sheet_name = 'Farmer_change_in_benefits', usecols = 'B:K', index_col = None , header = 0, nrows = 55)
                    benefits_change_period = benefits_change.loc[benefits_change['Year'].isin(current_period)]
    
                    benefits_change_period_trigger = benefits_change_period.loc[(benefits_change_period['IEE_october_end'] <= current_trigger_upper) & (benefits_change_period['IEE_october_end'] > current_trigger_lower)][current_demand].values
    
                    current_violin += benefits_change_period_trigger.tolist()
                    
                violin_time_series.append(current_violin)
                
                violin_labels.append('n: ' + str(len(current_violin)))
                
            current_plot = axs[row, column].violinplot(violin_time_series, showmeans = False, showextrema = False, widths = 0.8)
             
            for pc, color in zip(current_plot['bodies'], violin_colors):
                
                pc.set_facecolor(color)
                pc.set_alpha(1)
                                            
            for violin in range(len(violin_time_series)):
            
                axs[row, column].scatter(violin + 1, np.mean(violin_time_series[violin]), marker='o', s = 30, color = average_colors[violin])
 
            axs[row, column].set_ylim(-100, 100)  
            axs[row, column].set_xticks([1, 2, 3], labels = violin_labels, fontsize = 8)
            axs[row, column].set_yticks([-100, -50, 0, 50, 100], labels = ['-100', '-50', '0', '50', '100'], fontsize = 8)
            
            axs[row, column].axhline(y = 0, color = 'black', linestyle = '--', linewidth = 1) 
            
            if column == 2:
            
                axs[row, column].set_ylabel('Change in benefits', fontsize = 10, weight = 'normal')

    # Add left legend
    
    left_labels = ['Yes', 'No']

    left_patches = list(range(2))
    
    for current_patch in range(2):
        
        current_label = left_labels[current_patch]
               
        left_patches[current_patch] = mpatches.Patch(color = payment_colors[current_patch], label = current_label, alpha = 1)   
        
    legend = fig.legend(title = 'Indemnity paid', ncol = 2, loc = 3, bbox_to_anchor = (0.05, -0.06), handles = left_patches, title_fontsize = 16, fontsize = 12, frameon = True)

    legend.get_frame().set_edgecolor('black')
    legend.get_frame().set_linewidth(1)
    legend.get_frame().set_facecolor('white')
    
    # Add extra explanatory text
    
    fig.text(0.32, -0.05, 'Inner: Norm.\nCentral: Pre. & Al.\nOuter: Emer.', fontsize = 12, weight = 'normal', rotation = 'horizontal')

    # Add right legend
    
    right_labels = ['Norm.', 'Pre. & Al.', 'Emer.']

    right_patches = list(range(3))
    
    for current_patch in range(3):
        
        current_label = right_labels[current_patch]
               
        right_patches[current_patch] = mpatches.Patch(color = violin_colors[current_patch], label = current_label, alpha = 1)   
        
    legend = fig.legend(title = 'Premium type', ncol = 3, loc = 4, bbox_to_anchor = (0.95, -0.06), handles = right_patches, title_fontsize = 16, fontsize = 12, frameon = True)

    legend.get_frame().set_edgecolor('black')
    legend.get_frame().set_linewidth(1)
    legend.get_frame().set_facecolor('white')
    
    fig.tight_layout()               


def plot_influence_in_harvest(directory, triggers, franchises, premiums, losses):   
        
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    import numpy as np
    import pandas as pd
    
    ssps = ['ssp126', 'ssp370', 'ssp585']
    
    periods = ['2015-2040', '2041-2070']
    period_lists = [list(range(2015,2041)), list(range(2041,2071))]
    
    demands = ['Traditional', 'Jucar_Turia']
    demands_plot = ['Surface', 'Mixed']
    
    CC_models =  ['GFDL_ESM4', 'IPSL_CM6A', 'MPI_ESM1_2_HR', 'MRI_ESM2_0', 'UKESM1_0_11']
  
    fig, axs = plt.subplots(6, 4, figsize = [10,12])   
    
    for row in range(6):
        
        current_ssp = ssps[int(np.floor(row/2))]  
        current_period = period_lists[int(row%2)]
        current_period_text = periods[int(row%2)]
        
        ## Add percentage of payments
        
        payment_colors = ['limegreen', 'tomato']
        
        for column in range(2):
            
            if row == 0:
                
                if column%2 == 0:
                
                    fig.text(column/4 + 0.05, 1.03, 'a', fontsize = 25, weight = 'bold', rotation = 'horizontal')
              
            current_demand = demands[column]  
            current_demand_plot = demands_plot[column]  
            
            if column == 0:

                axs[row, column].set_ylabel(current_period_text +'\n', fontsize = 16, weight = 'normal')
              
                if row%2 == 0:
                
                    fig.text(-0.05, 1- row/6 -0.19, current_ssp, fontsize = 20, weight = 'bold', rotation = 'vertical')

            if row == 0:
        
                fig.text(column/4 + 0.10, 1.00, current_demand_plot, fontsize = 16, weight = 'normal', rotation = 'horizontal')        

            no_payment_time_series = np.zeros(4)
            payment_time_series = np.zeros(4)
            
            no_harvest_payments = []
            very_poor_harvest_payments = []
            poor_harvest_payments = []
            normal_harvest_payments = []
            
            number_of_years_per_type = list(range(4))

            for CC_model in CC_models:
            
                file_name = directory + 'IEE0' + str(int(np.round(triggers[row, column]*100,0))) + '_DF' + str(int(np.round(franchises[row, column]*100,0))) + '_PC' + str(int(np.round(premiums[row, column]*100,0))) + '_PL' + str(int(np.round(losses*100,0))) + '\\Insurance_results_' + CC_model + '_' + current_ssp + '.xlsx'

                original_benefits = pd.read_excel(file_name, sheet_name = 'Farmer_original_benefits', usecols = 'B:K', index_col = None , header = 0, nrows = 55)
                original_benefits_period = original_benefits.loc[original_benefits['Year'].isin(current_period)][current_demand].values    

                benefits_change = pd.read_excel(file_name, sheet_name = 'Farmer_change_in_benefits', usecols = 'B:K', index_col = None , header = 0, nrows = 55)
                benefits_change_period = benefits_change.loc[benefits_change['Year'].isin(current_period)][current_demand].values                 

                for benefit_value in range(len(original_benefits_period)):
                    
                    if original_benefits_period[benefit_value] <=  0.05 * np.max(original_benefits_period):
                        
                        if benefits_change_period[benefit_value] > 0:
                            
                            no_harvest_payments.append(1)
                            
                        else:
                            
                            no_harvest_payments.append(0)
                            
                    elif original_benefits_period[benefit_value] <=  0.25 * np.max(original_benefits_period):

                        if benefits_change_period[benefit_value] > 0:
                            
                            very_poor_harvest_payments.append(1)
                            
                        else:
                            
                            very_poor_harvest_payments.append(0)                                
                            
                    elif original_benefits_period[benefit_value] <=  0.50 * np.max(original_benefits_period):

                        if benefits_change_period[benefit_value] > 0:
                            
                            poor_harvest_payments.append(1)
                            
                        else:
                            
                            poor_harvest_payments.append(0)   

                    else:
                        
                        if benefits_change_period[benefit_value] > 0:
                            
                            normal_harvest_payments.append(1)
                            
                        else:
                            
                            normal_harvest_payments.append(0)   
                            
            number_of_years_per_type[0] = len(no_harvest_payments) 
            number_of_years_per_type[1] = len(very_poor_harvest_payments) 
            number_of_years_per_type[2] = len(poor_harvest_payments)
            number_of_years_per_type[3] = len(normal_harvest_payments) 
            
            label_per_type = ['n: ' + str(int(x)) for x in number_of_years_per_type]
                            
            try:
                                                                
                no_payment_time_series[0] = 1 - sum(no_harvest_payments) / len(no_harvest_payments)         
                payment_time_series[0] = sum(no_harvest_payments) / len(no_harvest_payments)  
                
            except:
                
                no_payment_time_series[0] = 0
                payment_time_series[0] = 0
                
            try:    

                no_payment_time_series[1] = 1 - sum(very_poor_harvest_payments) / len(very_poor_harvest_payments)         
                payment_time_series[1] = sum(very_poor_harvest_payments) / len(very_poor_harvest_payments)  

            except:
                
                no_payment_time_series[1] = 0
                payment_time_series[1] = 0
                
            try:
            
                no_payment_time_series[2] = 1 - sum(poor_harvest_payments) / len(poor_harvest_payments)         
                payment_time_series[2] = sum(poor_harvest_payments) / len(poor_harvest_payments)  
                
            except:
                
                no_payment_time_series[2] = 0
                payment_time_series[2] = 0      
                
            try:
            
                no_payment_time_series[3] = 1 - sum(normal_harvest_payments) / len(normal_harvest_payments)         
                payment_time_series[3] = sum(normal_harvest_payments) / len(normal_harvest_payments) 
                
            except:
            
                no_payment_time_series[2] = 0
                payment_time_series[2] = 0    
                    
            axs[row, column].bar([1,2,3,4], payment_time_series, width = 0.8, bottom = None, align = 'center', color = payment_colors[0])
            axs[row, column].bar([1,2,3,4], no_payment_time_series, width = 0.8, bottom = payment_time_series, align = 'center', color = payment_colors[1])
       
            axs[row, column].set_ylim(0, 1)  
            axs[row, column].set_xticks([1, 2, 3, 4], labels = ['None\n\n' + label_per_type[0], 'Very\npoor\n' + label_per_type[1], 'Poor\n\n' + label_per_type[2], 'Rest\n\n' + label_per_type[3]], fontsize = 8)
            axs[row, column].set_yticks([0, 0.25, 0.50,0.75, 1.00], labels = ['0%', '25%', '50%', '75%', '100%'], fontsize = 8)
    
        # Add circles with changes in types of years
 
        for column in range(2,4):
            
            if row == 0:
                
                if column%2 == 0:
                
                    fig.text(column/4 + 0.05, 1.03, 'b', fontsize = 25, weight = 'bold', rotation = 'horizontal')
   
            
            current_demand = demands[column-2]  
            current_demand_plot = demands_plot[column-2]  

            if row == 0:
        
                fig.text(column/4 + 0.10, 1.00, current_demand_plot, fontsize = 16, weight = 'normal', rotation = 'horizontal')        

            no_harvest_year_before = []
            no_harvest_year_after = []
            very_poor_harvest_before = []
            very_poor_harvest_after = []
            poor_harvest_before = []
            poor_harvest_after = []
            normal_harvest_before = []
            normal_harvest_after = []
            
            number_of_years_per_type_before = list(range(4))
            number_of_years_per_type_after = list(range(4))
                
            for CC_model in CC_models:
            
                file_name = directory + 'IEE0' + str(int(np.round(triggers[row, column-2]*100,0))) + '_DF' + str(int(np.round(franchises[row, column-2]*100,0))) + '_PC' + str(int(np.round(premiums[row, column-2]*100,0))) + '_PL' + str(int(np.round(losses*100,0))) + '\\Insurance_results_' + CC_model + '_' + current_ssp + '.xlsx'

                original_benefits = pd.read_excel(file_name, sheet_name = 'Farmer_original_benefits', usecols = 'B:K', index_col = None , header = 0, nrows = 55)
                original_benefits_period = original_benefits.loc[original_benefits['Year'].isin(current_period)][current_demand].values    

                final_benefits = pd.read_excel(file_name, sheet_name = 'Farmer_updated_benefits', usecols = 'B:K', index_col = None , header = 0, nrows = 55)
                final_benefits_period = final_benefits.loc[final_benefits['Year'].isin(current_period)][current_demand].values    

                for benefit_value in range(len(original_benefits_period)):
                    
                    if original_benefits_period[benefit_value] <=  0.05 * np.max(original_benefits_period):
                            
                        no_harvest_year_before.append(1)
                            
                    elif original_benefits_period[benefit_value] <=  0.25 * np.max(original_benefits_period):
                        
                        very_poor_harvest_before.append(1)
                          
                    elif original_benefits_period[benefit_value] <=  0.50 * np.max(original_benefits_period):
                        
                        poor_harvest_before.append(1)

                    else:
                        
                        normal_harvest_before.append(1)
                        
                for benefit_value in range(len(original_benefits_period)):
 
                    if final_benefits_period[benefit_value] <=  0.05 * np.max(original_benefits_period):
                            
                        no_harvest_year_after.append(1)
                            
                    elif final_benefits_period[benefit_value] <=  0.25 * np.max(original_benefits_period):
                        
                        very_poor_harvest_after.append(1)
                          
                    elif final_benefits_period[benefit_value] <=  0.50 * np.max(original_benefits_period):
                        
                        poor_harvest_after.append(1)

                    else:
                        
                        normal_harvest_after.append(1)
                            
            number_of_years_per_type_before[0] = len(no_harvest_year_before) 
            number_of_years_per_type_before[1] = len(very_poor_harvest_before) 
            number_of_years_per_type_before[2] = len(poor_harvest_before)
            number_of_years_per_type_before[3] = len(normal_harvest_before) 

            number_of_years_per_type_after[0] = len(no_harvest_year_after) 
            number_of_years_per_type_after[1] = len(very_poor_harvest_after) 
            number_of_years_per_type_after[2] = len(poor_harvest_after)
            number_of_years_per_type_after[3] = len(normal_harvest_after) 
            
            year_type_colors = ['navy', 'magenta', 'gold','lime']
            
            axs[row, column].pie(number_of_years_per_type_before, colors = year_type_colors, startangle = 90, frame = False, radius = 1, wedgeprops = dict(width = 0.50, edgecolor='black'))
            axs[row, column].pie(number_of_years_per_type_after, colors = year_type_colors, startangle = 90, frame = False, radius = 1.70, wedgeprops = dict(width = 0.50, edgecolor='black'))

            axs[row, column].set_aspect('equal')
            
    # Add left legend
    
    left_labels = ['Yes', 'No']

    left_patches = list(range(2))
    
    for current_patch in range(2):
        
        current_label = left_labels[current_patch]
               
        left_patches[current_patch] = mpatches.Patch(color = payment_colors[current_patch], label = current_label, alpha = 1)   
        
    legend = fig.legend(title = 'Indemnity paid', ncol = 2, loc = 3, bbox_to_anchor = (0.20, -0.06), handles = left_patches, title_fontsize = 16, fontsize = 12, frameon = True)

    legend.get_frame().set_edgecolor('black')
    legend.get_frame().set_linewidth(1)
    legend.get_frame().set_facecolor('white')
    
    # Add right legend

    right_labels = ['None (<5%)', 'Very poor (5%-25%)', 'Poor (25%-50%)', 'Rest (>50%)']

    right_patches = list(range(4))
    
    for current_patch in range(4):
        
        current_label = right_labels[current_patch]
               
        right_patches[current_patch] = mpatches.Patch(color = year_type_colors[current_patch], label = current_label, alpha = 1)   
        
    legend = fig.legend(title = 'Harvest type', ncol = 2, loc = 4, bbox_to_anchor = (1.00, -0.06), handles = right_patches, title_fontsize = 16, fontsize = 12, frameon = True)

    legend.get_frame().set_edgecolor('black')
    legend.get_frame().set_linewidth(1)
    legend.get_frame().set_facecolor('white')
    
    # Add extra explanatory text
    
    fig.text(0.70, -0.10, 'Inner: Before insurance\nOuter: After insurance', fontsize = 12, weight = 'normal', rotation = 'horizontal')
    
    fig.tight_layout()  

