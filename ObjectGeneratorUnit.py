import random

def create_random_priority_objects(uld_number, package_number, priority_package_density, economy_package_minimum_cost, economy_package_maximum_cost, uld_dimensions_lower, uld_dimensions_upper, uld_weight_limit_upper, uld_weight_limit_lower, package_dimensions_upper, package_dimensions_lower, package_weight_upper, package_weight_lower):

    economy_packages = []
    priority_packages = []
    ulds = []

    with open('ulds.txt','w') as file:
            
        for i in range(uld_number):
            name = "ULD-"+str(i+1)
            x = random.randint(uld_dimensions_lower[0], uld_dimensions_upper[0])
            y = random.randint(uld_dimensions_lower[1], uld_dimensions_upper[1])
            z = random.randint(uld_dimensions_lower[2], uld_dimensions_upper[2])
            weight_limit = random.randint(uld_weight_limit_lower, uld_weight_limit_upper)
            
            line = name+","+str(x)+","+str(y)+","+str(z)+","+str(weight_limit)+"\n"
            file.write(line)
    file.close()
    
    with open('packages.txt','w') as file:
        
        for i in range(package_number):
            name = "P-"+str(i+1)
            x = random.randint(package_dimensions_lower[0], package_dimensions_upper[0])
            y = random.randint(package_dimensions_lower[1], package_dimensions_upper[1])
            z = random.randint(package_dimensions_lower[2], package_dimensions_upper[2])
            weight = random.randint(package_weight_lower, package_weight_upper)

            priority_roll = random.randint(1,100)
            if priority_roll <= priority_package_density:                     
                line = name+","+str(x)+","+str(y)+","+str(z)+","+str(weight)+","+'Priority'+"\n"
            else:
                delay_cost = random.randint(economy_package_minimum_cost, economy_package_maximum_cost)
                line = name+","+str(x)+","+str(y)+","+str(z)+","+str(weight)+","+str(delay_cost)+"\n"
                
            file.write(line)
    file.close()
    
uld_number = 9
package_number = 200
priority_package_density = 20 #In terms of %
economy_package_minimum_cost = 10
economy_package_maximum_cost = 100
uld_dimensions_lower = (100,140,100)
uld_dimensions_upper = (240,320,240)
uld_weight_limit_upper = 2500
uld_weight_limit_lower = 1500
package_dimensions_upper = (100,100,100)
package_dimensions_lower = (4,4,4)
package_weight_upper = 30
package_weight_lower = 15

create_random_priority_objects(uld_number, package_number, priority_package_density, economy_package_minimum_cost, economy_package_maximum_cost, uld_dimensions_lower, uld_dimensions_upper, uld_weight_limit_upper, uld_weight_limit_lower, package_dimensions_upper, package_dimensions_lower, package_weight_upper, package_weight_lower)
