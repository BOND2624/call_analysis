import os
import csv
import pandas as pd
from datetime import datetime
from flask import Flask, render_template, request, jsonify, flash, redirect, url_for
from groq import Groq
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this'

# Initialize Groq client
client = Groq(api_key=os.getenv('GROQ_API_KEY'))

class TranscriptAnalyzer:
    def __init__(self):
        self.csv_file = 'transcript_analysis.csv'
        self.ensure_csv_exists()
    
    def ensure_csv_exists(self):
        """Create CSV file with headers if it doesn't exist"""
        if not os.path.exists(self.csv_file):
            with open(self.csv_file, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(['Timestamp', 'Transcript', 'Summary', 'Sentiment'])
    
    def analyze_transcript(self, transcript):
        """Analyze transcript using Groq API"""
        try:
            # Get summary
            summary_response = client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful assistant that summarizes customer service call transcripts. Provide a concise 2-3 sentence summary of the conversation."
                    },
                    {
                        "role": "user",
                        "content": f"Please summarize this customer call transcript:\n\n{transcript}"
                    }
                ],
                model="llama-3.1-8b-instant",
                temperature=0.3,
                max_tokens=150
            )
            
            summary = summary_response.choices[0].message.content.strip()
            
            # Get sentiment
            sentiment_response = client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are a sentiment analysis expert. Focus on the CUSTOMER'S emotional state and tone throughout the conversation. Look for signs of frustration, anger, satisfaction, or happiness. Classify as:\n- 'negative' if customer shows frustration, anger, complaints, or dissatisfaction\n- 'positive' if customer shows satisfaction, happiness, or gratitude\n- 'neutral' if customer is calm and matter-of-fact\n\nRespond with only one word: 'positive', 'neutral', or 'negative'."
                    },
                    {
                        "role": "user",
                        "content": f"Analyze the customer's sentiment in this call transcript. Pay attention to words like 'frustrated', 'tired', complaints, and emotional tone:\n\n{transcript}"
                    }
                ],
                model="llama-3.1-8b-instant",
                temperature=0.0,
                max_tokens=10
            )
            
            sentiment = sentiment_response.choices[0].message.content.strip().lower()
            
            # Ensure sentiment is one of the expected values
            if sentiment not in ['positive', 'neutral', 'negative']:
                sentiment = 'neutral'  # Default fallback
            
            return summary, sentiment
            
        except Exception as e:
            print(f"Error analyzing transcript: {e}")
            return f"Error: {str(e)}", "error"
    
    def save_to_csv(self, transcript, summary, sentiment):
        """Save analysis results to CSV file"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        with open(self.csv_file, 'a', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow([timestamp, transcript, summary, sentiment])

# Initialize analyzer
analyzer = TranscriptAnalyzer()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    transcript = request.form.get('transcript', '').strip()
    
    if not transcript:
        flash('Please enter a transcript to analyze.', 'error')
        return redirect(url_for('index'))
    
    # Analyze transcript
    summary, sentiment = analyzer.analyze_transcript(transcript)
    
    if sentiment == 'error':
        flash(f'Error analyzing transcript: {summary}', 'error')
        return redirect(url_for('index'))
    
    # Save to CSV
    analyzer.save_to_csv(transcript, summary, sentiment)
    
    # Display results
    results = {
        'transcript': transcript,
        'summary': summary,
        'sentiment': sentiment.title()
    }
    
    flash('Analysis completed successfully!', 'success')
    return render_template('results.html', results=results)

@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """API endpoint for programmatic access"""
    data = request.get_json()
    
    if not data or 'transcript' not in data:
        return jsonify({'error': 'Missing transcript in request'}), 400
    
    transcript = data['transcript'].strip()
    
    if not transcript:
        return jsonify({'error': 'Transcript cannot be empty'}), 400
    
    # Analyze transcript
    summary, sentiment = analyzer.analyze_transcript(transcript)
    
    if sentiment == 'error':
        return jsonify({'error': summary}), 500
    
    # Save to CSV
    analyzer.save_to_csv(transcript, summary, sentiment)
    
    return jsonify({
        'transcript': transcript,
        'summary': summary,
        'sentiment': sentiment,
        'status': 'success'
    })

@app.route('/history')
def history():
    """View analysis history"""
    try:
        df = pd.read_csv(analyzer.csv_file)
        # Convert to list of dictionaries for template
        history_data = df.to_dict('records')
        return render_template('history.html', history=history_data)
    except Exception as e:
        flash(f'Error loading history: {e}', 'error')
        return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)