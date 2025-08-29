import streamlit as st
import pandas as pd
import time

class BettingPredictor:
    def __init__(self):
        pass
    
    def get_decimal_part(self, odds):
        """Extract decimal part correctly"""
        if '.' in str(odds):
            decimal_str = str(odds).split('.')[1]
            if len(decimal_str) == 1:
                decimal_str += '0'
            return int(decimal_str)
        return 0
    
    def first_digit_matches_odds(self, value, odds_list):
        """Check if first digit of value matches first digit of any odds"""
        try:
            first_digit = int(str(value).split('.')[0][0])
            for i, odd in enumerate(odds_list):
                odd_first_digit = int(str(odd).split('.')[0][0])
                if first_digit == odd_first_digit:
                    return True, odd, ['H', 'D', 'A'][i]
        except (ValueError, IndexError):
            pass
        return False, None, None
    
    def first_digit_reasonable(self, value, odds_list):
        """Check if first digit of value is reasonable (similar to any odds digit)"""
        try:
            first_digit = int(str(value).split('.')[0][0])
            odds_digits = set()
            for odd in odds_list:
                odd_first_digit = int(str(odd).split('.')[0][0])
                odds_digits.add(odd_first_digit)
            min_odds_digit = min(odds_digits)
            max_odds_digit = max(odds_digits)
            return (min_odds_digit - 1 <= first_digit <= max_odds_digit + 1) or first_digit in odds_digits
        except (ValueError, IndexError):
            pass
        return False
    
    def integer_part_in_odds(self, value, odds_list):
        """Check if integer part of value appears in any odds"""
        integer_part = int(value)
        for i, odd in enumerate(odds_list):
            odd_str = str(odd)
            if str(integer_part) in odd_str:
                return True, odd, ['H', 'D', 'A'][i]
        return False, None, None
    
    def is_decimal_number(self, value):
        """Check if a number has decimal part (not a whole number)"""
        return abs(value - int(value)) > 0.0001
    
    def method1_decimal_sum(self, h_odds, d_odds, a_odds):
        """Method 1: Decimal Sum Method"""
        h_decimal = self.get_decimal_part(h_odds)
        d_decimal = self.get_decimal_part(d_odds)
        a_decimal = self.get_decimal_part(a_odds)
        decimal_sum = h_decimal + d_decimal + a_decimal
        divided_by_3 = decimal_sum / 3
        divided_by_10 = divided_by_3 / 10
        final_value = divided_by_10 / 3
        
        # Prediction logic
        prediction_mine = None
        rule_triggered = None
        div10_close_to_d = abs(divided_by_10 - d_odds) < 0.5
        div10_close_to_a = abs(divided_by_10 - a_odds) < 0.5
        d_and_a_high = d_odds > 3.0 and a_odds > 3.0
        
        if div10_close_to_d and div10_close_to_a and d_and_a_high:
            prediction_mine = "2X"
            rule_triggered = "Double Chance Rule: Divided_by_10 close to both high Draw and Away odds"
        elif all(odd > 2.0 for odd in [h_odds, d_odds, a_odds]):
            larger_value = max(divided_by_10, final_value)
            best_match = None
            min_diff = float('inf')
            odds = {'H': h_odds, 'D': d_odds, 'A': a_odds}
            for outcome, odd in odds.items():
                odd_decimal = self.get_decimal_part(odd)
                larger_decimal = self.get_decimal_part(larger_value)
                decimal_diff = abs(larger_decimal - odd_decimal)
                if decimal_diff <= 10:
                    diff = abs(odd - larger_value)
                    if diff < min_diff:
                        min_diff = diff
                        best_match = outcome
                else:
                    diff = abs(odd - larger_value)
                    if diff < min_diff:
                        min_diff = diff
                        best_match = outcome
            prediction_mine = best_match
            rule_triggered = "All Odds > 2.0 Rule: Using larger calculated value with decimal similarity"
        else:
            values_to_check = [divided_by_10, final_value]
            odds = {'H': h_odds, 'D': d_odds, 'A': a_odds}
            min_diff = float('inf')
            best_match = None
            for outcome, odd in odds.items():
                for val in values_to_check:
                    diff = abs(odd - val)
                    if diff < min_diff:
                        min_diff = diff
                        best_match = outcome
            prediction_mine = best_match
            rule_triggered = "Standard Rule: Closest match to calculated values"
        
        return prediction_mine, rule_triggered, {
            'decimal_sum': decimal_sum,
            'divided_by_3': divided_by_3,
            'divided_by_10': divided_by_10,
            'final_value': final_value
        }
    
    def method2_geometric(self, h_odds, d_odds, a_odds):
        """Method 2: Geometric Theory Method"""
        odds_list = [h_odds, d_odds, a_odds]
        sorted_odds = sorted(odds_list)
        odds_mapping = {}
        for i, odd in enumerate([h_odds, d_odds, a_odds]):
            odds_mapping[odd] = ['H', 'D', 'A'][i]
        lowest, middle, highest = sorted_odds[0], sorted_odds[1], sorted_odds[2]
        ratio1 = middle / lowest
        ratio2 = highest / middle
        difference = abs(ratio1 - ratio2)
        
        if difference < 0.1:
            prediction_geo = odds_mapping[middle]
            geo_rule = "Close to Geometric Progression: Ratios very similar"
        elif ratio1 > ratio2:
            prediction_geo = odds_mapping[lowest]
            geo_rule = "Home Favored: Ratio1 > Ratio2"
        else:
            prediction_geo = odds_mapping[highest]
            geo_rule = "Away Favored: Ratio1 < Ratio2"
        
        return prediction_geo, geo_rule
    
    def method3_approach1(self, h_odds, d_odds, a_odds):
        """Method 3 - Approach 1: Divide by 3 repeatedly"""
        draw_decimal = self.get_decimal_part(d_odds)
        odds_list = [h_odds, d_odds, a_odds]
        current_value = draw_decimal
        step = 0
        approach1_prediction = None
        approach1_rule = ""
        final_step_info = ""
        
        while step < 10:
            current_value = current_value / 3
            step += 1
            if self.is_decimal_number(current_value) and 1.0 <= current_value < 10.0:
                if self.first_digit_reasonable(current_value, odds_list):
                    final_step_info = f"Step {step}: {draw_decimal}" + "/3" * step + f" = {current_value:.4f}"
                    matches, matching_odd, outcome = self.first_digit_matches_odds(current_value, odds_list)
                    if matches:
                        approach1_prediction = outcome
                        approach1_rule = f"Reasonable single-digit decimal {current_value:.4f} - first digit matches {matching_odd} ({outcome} odds)"
                        break
                    else:
                        min_diff = float('inf')
                        for i, odd in enumerate([h_odds, d_odds, a_odds]):
                            diff = abs(odd - current_value)
                            if diff < min_diff:
                                min_diff = diff
                                approach1_prediction = ['H', 'D', 'A'][i]
                        approach1_rule = f"Reasonable single-digit decimal {current_value:.4f} closest to {approach1_prediction} odds"
                        break
        if not approach1_prediction:
            min_diff = float('inf')
            for i, odd in enumerate([h_odds, d_odds, a_odds]):
                diff = abs(odd - current_value)
                if diff < min_diff:
                    min_diff = diff
                    approach1_prediction = ['H', 'D', 'A'][i]
            approach1_rule = f"Fallback - closest to {approach1_prediction}"
            final_step_info = f"Final: {current_value:.4f}"
        
        return approach1_prediction, approach1_rule, final_step_info
    
    def method3_approach2(self, h_odds, d_odds, a_odds):
        """Method 3 - Approach 2: Divide by 3 then by 10"""
        draw_decimal = self.get_decimal_part(d_odds)
        odds_list = [h_odds, d_odds, a_odds]
        approach2_step1 = draw_decimal / 3
        approach2_value = approach2_step1 / 10
        has_integer, matching_odd, approach2_prediction = self.integer_part_in_odds(approach2_value, odds_list)
        
        if has_integer:
            approach2_rule = f"Integer part {int(approach2_value)} appears in {matching_odd} ({approach2_prediction} odds)"
        else:
            min_diff = float('inf')
            for i, odd in enumerate([h_odds, d_odds, a_odds]):
                diff = abs(odd - approach2_value)
                if diff < min_diff:
                    min_diff = diff
                    approach2_prediction = ['H', 'D', 'A'][i]
            approach2_rule = f"No integer match, closest to {approach2_prediction}"
        
        return approach2_prediction, approach2_rule, {
            'step1': approach2_step1,
            'final_value': approach2_value
        }
    
    def advanced_prime_theory(self, home_odd, draw_odd, away_odd):
        """Check multiple prime patterns"""
        primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97]
        
        def get_prime_score(odd):
            decimal = int((odd % 1) * 100)
            score = 0
            if decimal in primes:
                score += 3
            first_digit = decimal // 10
            second_digit = decimal % 10
            if first_digit in primes:
                score += 1
            if second_digit in primes:
                score += 1
            return score
        
        scores = {
            'H': get_prime_score(home_odd),
            'D': get_prime_score(draw_odd),
            'A': get_prime_score(away_odd)
        }
        return max(scores.items(), key=lambda x: x[1])[0]
    
    def prime_sum_theory(self, home_odd, draw_odd, away_odd):
        """Sum of digits in decimal part"""
        primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
        
        def digit_sum_is_prime(odd):
            decimal = int((odd % 1) * 100)
            digit_sum = (decimal // 10) + (decimal % 10)
            return digit_sum in primes
        
        if digit_sum_is_prime(home_odd):
            return 'H'
        elif digit_sum_is_prime(draw_odd):
            return 'D'
        elif digit_sum_is_prime(away_odd):
            return 'A'
        else:
            return 'H'

def main():
    st.set_page_config(page_title="⚽ Football Betting Predictor", page_icon="⚽", layout="wide")
    # Header
    st.title("⚽ Football Betting Predictor")
    st.markdown("---")
    
    # Initialize predictor
    predictor = BettingPredictor()
    
    # Input section
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("🏠 Team Information")
        home_team = st.text_input("Home Team", placeholder="Enter home team name")
        away_team = st.text_input("Away Team", placeholder="Enter away team name")
    with col2:
        st.subheader("🎲 Odds Input")
        # Fix: Make it easier to edit by setting value to None initially
        h_odds = st.number_input("Home Odds (H)", min_value=1.01, value=None, step=0.01, format="%.2f")
        d_odds = st.number_input("Draw Odds (D)", min_value=1.01, value=None, step=0.01, format="%.2f")
        a_odds = st.number_input("Away Odds (A)", min_value=1.01, value=None, step=0.01, format="%.2f")
    
    if st.button("🚀 Generate Predictions", type="primary"):
        # Fix: Check if odds are entered
        if h_odds is None or d_odds is None or a_odds is None:
            st.error("Please enter all three odds values!")
            return
            
        if home_team and away_team:
            # Display match info
            st.markdown("---")
            st.subheader(f"📊 Match Analysis: {home_team} vs {away_team}")
            
            # Show odds
            odds_df = pd.DataFrame({
                'Outcome': ['Home (H)', 'Draw (D)', 'Away (A)'],
                'Team': [home_team, 'Draw', away_team],
                'Odds': [h_odds, d_odds, a_odds]
            })
            st.dataframe(odds_df, use_container_width=True)
            
            # Calculate all predictions
            with st.spinner("Calculating predictions..."):
                # Method 1
                pred1, rule1, method1_data = predictor.method1_decimal_sum(h_odds, d_odds, a_odds)
                # Method 2
                pred2, rule2 = predictor.method2_geometric(h_odds, d_odds, a_odds)
                # Method 3 - Approach 1
                pred3_app1, rule3_app1, step_info = predictor.method3_approach1(h_odds, d_odds, a_odds)
                # Method 3 - Approach 2
                pred3_app2, rule3_app2, method3_app2_data = predictor.method3_approach2(h_odds, d_odds, a_odds)
                # Method 4 - Prime theories
                pred4_adv = predictor.advanced_prime_theory(h_odds, d_odds, a_odds)
                pred4_sum = predictor.prime_sum_theory(h_odds, d_odds, a_odds)
                
                # Display results
                st.markdown("---")
                st.subheader("🎯 Predictions Results")
                
                # Create predictions summary table
                predictions_df = pd.DataFrame({
                    'Method': [
                        'Method 1: Decimal Sum',
                        'Method 2: Geometric Theory', 
                        'Method 3: Approach 1 (Divide by 3)',
                        'Method 3: Approach 2 (Divide by 3 then 10)',
                        'Method 4: Advanced Prime Theory',
                        'Method 4: Prime Sum Theory'
                    ],
                    'Prediction': [pred1, pred2, pred3_app1, pred3_app2, pred4_adv, pred4_sum],
                    'Team': [
                        home_team if pred1 == 'H' else (away_team if pred1 == 'A' else ('Draw' if pred1 == 'D' else 'Draw/Away')),
                        home_team if pred2 == 'H' else (away_team if pred2 == 'A' else 'Draw'),
                        home_team if pred3_app1 == 'H' else (away_team if pred3_app1 == 'A' else 'Draw'),
                        home_team if pred3_app2 == 'H' else (away_team if pred3_app2 == 'A' else 'Draw'),
                        home_team if pred4_adv == 'H' else (away_team if pred4_adv == 'A' else 'Draw'),
                        home_team if pred4_sum == 'H' else (away_team if pred4_sum == 'A' else 'Draw')
                    ]
                })
                st.dataframe(predictions_df, use_container_width=True)
                
                # Detailed calculations
                st.markdown("---")
                st.subheader("📈 Detailed Calculations")
                
                # Method 1 details
                st.markdown("### Method 1: Decimal Sum Method")
                method1_details = pd.DataFrame({
                    'Step': ['Sum of decimals', 'Divided by 3', 'Divided by 10', 'Final value (÷3 again)'],
                    'Value': [
                        method1_data['decimal_sum'],
                        f"{method1_data['divided_by_3']:.4f}",
                        f"{method1_data['divided_by_10']:.4f}",
                        f"{method1_data['final_value']:.4f}"
                    ]
                })
                st.dataframe(method1_details, use_container_width=True)
                st.info(f"**Rule:** {rule1}")
                
                # Method 3 details
                st.markdown("### Method 3: Draw Decimal Division Method")
                col3, col4 = st.columns(2)
                with col3:
                    st.markdown("#### Approach 1: Divide by 3 repeatedly")
                    draw_decimal = predictor.get_decimal_part(d_odds)
                    st.write(f"Draw decimal part: **{draw_decimal}**")
                    st.write(f"**{step_info}**")
                    st.info(f"**Rule:** {rule3_app1}")
                with col4:
                    st.markdown("#### Approach 2: Divide by 3 then by 10")
                    approach2_details = pd.DataFrame({
                        'Step': [f'{draw_decimal}/3', 'Divided by 10'],
                        'Value': [
                            f"{method3_app2_data['step1']:.4f}",
                            f"{method3_app2_data['final_value']:.4f}"
                        ]
                    })
                    st.dataframe(approach2_details, use_container_width=True)
                    st.info(f"**Rule:** {rule3_app2}")
                
                # Method 2 details
                st.markdown("### Method 2: Geometric Theory Method")
                st.info(f"**Rule:** {rule2}")
                
                # Add the comparison table at the end
                st.markdown("---")
                st.subheader("📋 Comparison Summary Table")
                
                # Display odds above the table
                st.markdown(f"**Home Odds (H): {h_odds} | Draw Odds (D): {d_odds} | Away Odds (A): {a_odds}**")
                
                # Create comparison table data
                comparison_data = {
                    'Method 1: Decimal Sum Method': [
                        f"Divided by 10: {method1_data['divided_by_10']:.4f}",
                        f"Final value (÷3 again): {method1_data['final_value']:.4f}"
                    ],
                    'Method 3: Draw Decimal Division Method': [
                        f"Approach 1: {step_info}",
                        f"Approach 2: {method3_app2_data['final_value']:.4f}"
                    ]
                }
                
                # Create and display comparison table
                comparison_df = pd.DataFrame(comparison_data)
                st.dataframe(comparison_df, use_container_width=True)
                
        else:
            st.error("Please enter both team names!")

if __name__ == "__main__":
    main()