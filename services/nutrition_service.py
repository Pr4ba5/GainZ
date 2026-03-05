from models.nutrition_model import MacroCalculator

class NutritionService:
    """Service for nutrition calculations"""
    
    def calculate_macros(self, weight, height, age, gender, activity_level, goal):
        """Calculate macros for user"""
        calculator = MacroCalculator(weight, height, age, gender, activity_level, goal)
        return calculator.to_dict()
    
    def get_macro_recommendations(self, weight, height, age, gender, activity_level, goal):
        """Get detailed macro recommendations"""
        result = self.calculate_macros(weight, height, age, gender, activity_level, goal)
        
        macros = result['macros']
        percentages = result['percentages']
        
        recommendations = {
            'daily_calories': macros['calories'],
            'daily_protein_g': int(macros['protein']),
            'daily_carbs_g': int(macros['carbs']),
            'daily_fats_g': int(macros['fats']),
            'protein_percent': percentages['protein_percent'],
            'carbs_percent': percentages['carbs_percent'],
            'fats_percent': percentages['fats_percent'],
            'bmr': macros['bmr'],
            'tdee': macros['tdee'],
            'goal': goal,
            'activity_level': activity_level
        }
        
        return recommendations
    
    def get_calorie_adjustment(self, current_goal, new_goal, tdee):
        """Get calorie adjustment when goal changes"""
        adjustments = {
            'maintain': 0,
            'bulk': 300,
            'cut': -500,
            'aggressive_bulk': 500
        }
        
        current_adj = adjustments.get(current_goal, 0)
        new_adj = adjustments.get(new_goal, 0)
        
        return {
            'previous_calories': tdee + current_adj,
            'new_calories': tdee + new_adj,
            'difference': (tdee + new_adj) - (tdee + current_adj)
        }
    
    def get_meal_frequency_breakdown(self, daily_calories, meals_per_day=3):
        """Break down daily calories into meals"""
        calories_per_meal = daily_calories / meals_per_day
        
        return {
            'meals_per_day': meals_per_day,
            'calories_per_meal': int(calories_per_meal),
            'meal_breakdown': [int(calories_per_meal) for _ in range(meals_per_day)]
        }
    
    def estimate_weight_change(self, goal, weeks=4):
        """Estimate potential weight change in weeks"""
        # 1 lb of body fat ≈ 3500 calories
        if goal == 'cut':
            weekly_deficit = 500 * 7  # 500 cal deficit = 1 lb per week
            estimated_loss = (weekly_deficit * weeks) / 3500
            return {
                'goal': goal,
                'timeframe_weeks': weeks,
                'estimated_weight_change': round(estimated_loss, 1),
                'change_direction': 'loss'
            }
        elif goal == 'bulk':
            weekly_surplus = 300 * 7  # 300 cal surplus ≈ 0.6 lb per week
            estimated_gain = (weekly_surplus * weeks) / 3500
            return {
                'goal': goal,
                'timeframe_weeks': weeks,
                'estimated_weight_change': round(estimated_gain, 1),
                'change_direction': 'gain'
            }
        elif goal == 'aggressive_bulk':
            weekly_surplus = 500 * 7
            estimated_gain = (weekly_surplus * weeks) / 3500
            return {
                'goal': goal,
                'timeframe_weeks': weeks,
                'estimated_weight_change': round(estimated_gain, 1),
                'change_direction': 'gain'
            }
        else:
            return {
                'goal': goal,
                'timeframe_weeks': weeks,
                'estimated_weight_change': 0,
                'change_direction': 'maintain'
            }
