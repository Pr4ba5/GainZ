class MacroCalculator:
    """Macro calculator using Mifflin-St Jeor formula"""
    
    ACTIVITY_MULTIPLIERS = {
        'sedentary': 1.2,
        'light': 1.375,
        'moderate': 1.55,
        'very_active': 1.725,
        'extremely_active': 1.9
    }
    
    MACRO_RATIOS = {
        'maintain': {'protein': 0.30, 'carbs': 0.45, 'fats': 0.25},
        'bulk': {'protein': 0.30, 'carbs': 0.50, 'fats': 0.20},
        'cut': {'protein': 0.35, 'carbs': 0.40, 'fats': 0.25},
        'aggressive_bulk': {'protein': 0.25, 'carbs': 0.55, 'fats': 0.20}
    }
    
    def __init__(self, weight, height, age, gender, activity_level, goal):
        self.weight = float(weight)  # kg
        self.height = float(height)  # cm
        self.age = int(age)
        self.gender = gender.lower()
        self.activity_level = activity_level.lower()
        self.goal = goal.lower()
    
    def calculate_bmr(self):
        """Calculate Basal Metabolic Rate using Mifflin-St Jeor formula"""
        if self.gender == 'male':
            bmr = (10 * self.weight) + (6.25 * self.height) - (5 * self.age) + 5
        else:  # female
            bmr = (10 * self.weight) + (6.25 * self.height) - (5 * self.age) - 161
        
        return round(bmr, 0)
    
    def calculate_tdee(self):
        """Calculate Total Daily Energy Expenditure"""
        bmr = self.calculate_bmr()
        multiplier = self.ACTIVITY_MULTIPLIERS.get(self.activity_level, 1.55)
        tdee = bmr * multiplier
        return round(tdee, 0)
    
    def calculate_goal_calories(self):
        """Calculate calories based on goal"""
        tdee = self.calculate_tdee()
        
        if self.goal == 'maintain':
            return round(tdee, 0)
        elif self.goal == 'bulk':
            return round(tdee + 300, 0)
        elif self.goal == 'cut':
            return round(tdee - 500, 0)
        elif self.goal == 'aggressive_bulk':
            return round(tdee + 500, 0)
        
        return round(tdee, 0)
    
    def calculate_macros(self):
        """Calculate macro breakdown"""
        calories = self.calculate_goal_calories()
        ratios = self.MACRO_RATIOS.get(self.goal, self.MACRO_RATIOS['maintain'])
        
        protein_cals = calories * ratios['protein']
        carbs_cals = calories * ratios['carbs']
        fats_cals = calories * ratios['fats']
        
        # 1g protein = 4 cals, 1g carbs = 4 cals, 1g fat = 9 cals
        return {
            'calories': int(calories),
            'protein': round(protein_cals / 4, 0),  # grams
            'carbs': round(carbs_cals / 4, 0),      # grams
            'fats': round(fats_cals / 9, 0),        # grams
            'bmr': int(self.calculate_bmr()),
            'tdee': int(self.calculate_tdee())
        }
    
    def get_macro_percentages(self):
        """Get macro percentages for display"""
        macros = self.calculate_macros()
        calories = macros['calories']
        
        return {
            'protein_percent': round((macros['protein'] * 4 / calories) * 100, 1),
            'carbs_percent': round((macros['carbs'] * 4 / calories) * 100, 1),
            'fats_percent': round((macros['fats'] * 9 / calories) * 100, 1)
        }
    
    def to_dict(self):
        """Return full nutrition data"""
        macros = self.calculate_macros()
        percentages = self.get_macro_percentages()
        
        return {
            'macros': macros,
            'percentages': percentages,
            'goal': self.goal,
            'activity_level': self.activity_level
        }
