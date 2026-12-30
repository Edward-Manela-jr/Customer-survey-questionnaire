import csv
import json
import os
from datetime import datetime
from flask import Flask, render_template_string, request, redirect, url_for, Response

app = Flask(__name__)
CSV_FILE = 'survey_responses.csv'

# Supabase config (optional; falls back to CSV if not set)
SUPABASE_URL = os.environ.get('SUPABASE_URL')
SUPABASE_KEY = os.environ.get('SUPABASE_KEY')
supabase = None
if SUPABASE_URL and SUPABASE_KEY:
    from supabase import create_client
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Customer Survey Questionnaire - Aeronautical Meteorological Services</title>
    <style>
        body {
            font-family: "Times New Roman", Times, serif;
            background-color: #f4f4f9;
            color: #111;
            margin: 0;
            padding: 20px;
            display: flex;
            justify-content: center;
        }
        .container {
            background: #fff;
            max-width: 750px;
            width: 100%;
            padding: 40px 50px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
            border: 1px solid #ddd;
        }
        header {
            text-align: center;
            margin-bottom: 25px;
        }
        header h1 {
            font-size: 18px;
            margin: 0;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        header h2 {
            font-size: 16px;
            font-weight: normal;
            margin: 5px 0 0 0;
        }
        .info-block {
            margin-bottom: 15px;
            font-size: 15px;
            line-height: 1.4;
        }
        .info-block strong {
            display: block;
            margin-bottom: 3px;
        }
        .rating-scale {
            margin-bottom: 25px;
            font-size: 15px;
        }
        .section-title {
            font-size: 16px;
            font-weight: bold;
            margin-top: 28px;
            margin-bottom: 12px;
        }
        .question-group {
            margin-bottom: 18px;
            padding-left: 15px;
            font-size: 15px;
        }
        .question-label {
            margin-bottom: 8px;
            display: block;
        }
        .checkbox-list label {
            display: block;
            margin-bottom: 6px;
            cursor: pointer;
        }
        .inline-options label {
            display: inline-block;
            margin-right: 18px;
            cursor: pointer;
        }
        input[type="text"] {
            border: none;
            border-bottom: 1px solid #333;
            font-family: inherit;
            font-size: 15px;
            padding: 2px 5px;
            width: 250px;
            outline: none;
        }
        input[type="text"]:focus {
            border-bottom: 2px solid #0056b3;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 8px;
            font-size: 15px;
        }
        th, td {
            border: 1px solid #444;
            padding: 8px 10px;
        }
        th {
            background-color: #d9d9d9;
            font-weight: bold;
            text-align: center;
        }
        th.left-align {
            text-align: left;
        }
        td.num-col {
            text-align: center;
            width: 40px;
        }
        td.radio-col {
            text-align: center;
            width: 35px;
        }
        textarea {
            width: 100%;
            box-sizing: border-box;
            margin-top: 6px;
            padding: 8px;
            font-family: inherit;
            font-size: 15px;
            border: 1px solid #999;
            border-radius: 3px;
            resize: vertical;
        }
        textarea:focus {
            border-color: #0056b3;
            outline: none;
        }
        .thank-you {
            text-align: center;
            font-weight: bold;
            text-decoration: underline;
            margin-top: 35px;
            margin-bottom: 15px;
            font-size: 15px;
            letter-spacing: 0.5px;
        }
        .btn-submit {
            display: block;
            width: 100%;
            background-color: #2c3e50;
            color: white;
            font-family: Arial, sans-serif;
            font-size: 16px;
            padding: 12px;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            margin-top: 30px;
        }
        .btn-submit:hover {
            background-color: #1a252f;
        }
        .btn-reset {
            display: inline-block;
            width: auto;
            background-color: #7f8c8d;
            color: white;
            font-family: Arial, sans-serif;
            font-size: 16px;
            padding: 12px 24px;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            margin-left: 10px;
            text-decoration: none;
            text-align: center;
        }
        .btn-reset:hover {
            background-color: #636e72;
        }
        .alert {
            background-color: #d4edda;
            color: #155724;
            padding: 12px;
            border: 1px solid #c3e6cb;
            border-radius: 4px;
            margin-bottom: 20px;
            font-family: Arial, sans-serif;
            font-size: 14px;
            text-align: center;
        }
    </style>
</head>
<body>

<div class="container">

    <header>
        <h1>CUSTOMER SURVEY QUESTIONNAIRE</h1>
        <h2>Aeronautical Meteorological Services</h2>
    </header>

    <div class="info-block">
        <strong>Purpose:</strong>
        This survey aims to evaluate your satisfaction with the aeronautical meteorological services provided and identify areas for improvement in line with WMO, ICAO and ISO 9001:2015 quality standards
    </div>

    <div class="info-block">
        <strong>Instructions:</strong>
        Please tick (&#10003;) or select the most appropriate response.
    </div>

    <div class="rating-scale">
        <strong>Rating scale:</strong><br>
        1 = Very Dissatisfied | 2 = Dissatisfied | 3 = Neutral | 4 = Satisfied | 5 = Very Satisfied
    </div>

    <form method="POST" action="/">
        <!-- SECTION A -->
        <div class="section-title">Section A: Customer Profile</div>

        <div class="question-group">
            <span class="question-label">1. &nbsp; Type of Organization:</span>
            <div class="checkbox-list" style="padding-left: 22px;">
                <label><input type="radio" name="org_type" value="Airline Operator"> Airline Operator</label>
                <label><input type="radio" name="org_type" value="Pilot"> Pilot</label>
                <label><input type="radio" name="org_type" value="Air Traffic Control"> Air Traffic Control</label>
                <label><input type="radio" name="org_type" value="Ground Handling"> Ground Handling</label>
                <label>
                    <input type="radio" name="org_type" value="Other" id="other_radio"> Other (please specify): 
                    <input type="text" name="org_other_text" onclick="document.getElementById('other_radio').checked = true;">
                </label>
            </div>
        </div>

        <div class="question-group">
            <span class="question-label">2. &nbsp; Frequency of Use:</span>
            <div class="inline-options" style="padding-left: 22px;">
                <label><input type="radio" name="frequency" value="Daily"> Daily</label>
                <label><input type="radio" name="frequency" value="Weekly"> Weekly</label>
                <label><input type="radio" name="frequency" value="Monthly"> Monthly</label>
                <label><input type="radio" name="frequency" value="Occasionally"> Occasionally</label>
            </div>
        </div>

        <div class="question-group">
            <label for="location">3. &nbsp; Location/Airport: &nbsp;</label>
            <input type="text" id="location" name="location" placeholder="e.g., HMNIA">
        </div>

        <!-- SECTIONS B TO F -->
        {% set sections = [
            ("Section B: Service Quality", [
                (4, "q4", "Timeliness of meteorological information delivery"),
                (5, "q5", "Accuracy of weather forecasts and reports"),
                (6, "q6", "Clarity and ease of understanding of information"),
                (7, "q7", "Availability of services when required"),
                (8, "q8", "Reliability and consistency of services")
            ]),
            ("Section C: Communication & Support", [
                (9, "q9", "Responsiveness of staff"),
                (10, "q10", "Professionalism and competence"),
                (11, "q11", "Effectiveness of communication channels"),
                (12, "q12", "Accessibility of staff")
            ]),
            ("Section D: Products & Information", [
                (13, "q13", "Quality of METAR, TAF, SIGMET reports"),
                (14, "q14", "Usefulness for operational decision-making"),
                (15, "q15", "Adequacy of hazardous weather warnings")
            ]),
            ("Section E: Systems & Technology", [
                (16, "q16", "Reliability of dissemination systems"),
                (17, "q17", "Ease of access (web/app/platforms)"),
                (18, "q18", "Timeliness of updates")
            ]),
            ("Section F: Overall Satisfaction", [
                (19, "q19", "Overall satisfaction"),
                (20, "q20", "Meeting operational needs"),
                (21, "q21", "Likelihood to continue use"),
                (22, "q22", "Likelihood to recommend")
            ])
        ] %}

        {% for section_title, questions in sections %}
        <div class="section-title">{{ section_title }}</div>
        <table>
            <thead>
                <tr>
                    <th>No.</th>
                    <th class="left-align">Question</th>
                    <th>1</th>
                    <th>2</th>
                    <th>3</th>
                    <th>4</th>
                    <th>5</th>
                </tr>
            </thead>
            <tbody>
                {% for num, name, text in questions %}
                <tr>
                    <td class="num-col">{{ num }}</td>
                    <td>{{ text }}</td>
                    {% for score in range(1, 6) %}
                    <td class="radio-col">
                        <input type="radio" name="{{ name }}" value="{{ score }}">
                    </td>
                    {% endfor %}
                </tr>
                {% endfor %}
            </tbody>
        </table>
        {% endfor %}

        <!-- SECTION G: Open Feedback -->
        <div class="section-title">Section G: Open Feedback</div>

        <div class="question-group">
            <label for="q23" class="question-label">23. &nbsp; What challenges or issues have you experienced?</label>
            <div style="padding-left: 22px;">
                <textarea id="q23" name="q23" rows="2"></textarea>
            </div>
        </div>

        <div class="question-group">
            <label for="q24" class="question-label">24. &nbsp; Suggestions for improvement:</label>
            <div style="padding-left: 22px;">
                <textarea id="q24" name="q24" rows="2"></textarea>
            </div>
        </div>

        <div class="question-group">
            <label for="q25" class="question-label">25. &nbsp; Additional comments:</label>
            <div style="padding-left: 22px;">
                <textarea id="q25" name="q25" rows="2"></textarea>
            </div>
        </div>

        <!-- SECTION H: ISO 9001:2015 Focus -->
        <div class="section-title">Section H: ISO 9001:2015 Focus</div>

        <div class="question-group">
            <span class="question-label">26. &nbsp; Are you aware of any service improvements in recent years?</span>
            <div class="inline-options" style="padding-left: 22px;">
                <label><input type="radio" name="q26" value="Yes"> Yes</label>
                <label><input type="radio" name="q26" value="No"> No</label>
            </div>
        </div>

        <div class="question-group">
            <span class="question-label">27. &nbsp; Do you feel your feedback is considered and acted upon?</span>
            <div class="inline-options" style="padding-left: 22px;">
                <label><input type="radio" name="q27" value="Yes"> Yes</label>
                <label><input type="radio" name="q27" value="No"> No</label>
                <label><input type="radio" name="q27" value="Not Sure"> Not Sure</label>
            </div>
        </div>

        <div class="question-group">
            <span class="question-label">28. &nbsp; Rate our commitment to quality improvement:</span>
            <div class="inline-options" style="padding-left: 22px;">
                {% for score in range(1, 6) %}
                <label><input type="radio" name="q28" value="{{ score }}"> {{ score }}</label>
                {% endfor %}
            </div>
        </div>

        <button type="submit" class="btn-submit">Submit Survey Response</button>
        <button type="reset" class="btn-reset">Clear Form</button>
    </form>
</div>

</body>
</html>
"""

THANK_YOU_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Thank You - Customer Survey</title>
    <style>
        body {
            font-family: "Times New Roman", Times, serif;
            background-color: #f4f4f9;
            color: #111;
            margin: 0;
            padding: 20px;
            display: flex;
            justify-content: center;
            min-height: 100vh;
        }
        .container {
            background: #fff;
            max-width: 600px;
            width: 100%;
            padding: 40px 50px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
            border: 1px solid #ddd;
            text-align: center;
        }
        header {
            margin-bottom: 30px;
        }
        header h1 {
            font-size: 24px;
            margin: 0;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            color: #155724;
        }
        header h2 {
            font-size: 16px;
            font-weight: normal;
            margin: 8px 0 0 0;
            color: #555;
        }
        .message {
            font-size: 16px;
            line-height: 1.6;
            margin-bottom: 30px;
            color: #333;
        }
        .btn {
            display: inline-block;
            background-color: #2c3e50;
            color: white;
            font-family: Arial, sans-serif;
            font-size: 16px;
            padding: 12px 28px;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            text-decoration: none;
            margin-right: 10px;
        }
        .btn:hover {
            background-color: #1a252f;
        }
        .btn-outline {
            background-color: transparent;
            color: #2c3e50;
            border: 2px solid #2c3e50;
        }
        .btn-outline:hover {
            background-color: #f4f4f9;
        }
    </style>
</head>
<body>

<div class="container">
    <header>
        <h1>Thank You!</h1>
        <h2>Your survey response has been saved successfully.</h2>
    </header>

    <div class="message">
        We appreciate your feedback on the aeronautical meteorological services.
        Your responses have been recorded and will be used to improve service quality
        in line with WMO, ICAO and ISO 9001:2015 standards.
    </div>

    <a href="/" class="btn">Submit Another Response</a>
    <a href="/" class="btn btn-outline">Return to Survey</a>
</div>

</body>
</html>
"""

RECORDS_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Survey Responses - Aeronautical Meteorological Services</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body {
            font-family: "Times New Roman", Times, serif;
            background-color: #f4f4f9;
            color: #111;
            margin: 0;
            padding: 20px;
            display: flex;
            justify-content: center;
        }
        .container {
            background: #fff;
            max-width: 1400px;
            width: 100%;
            padding: 20px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
            border: 1px solid #ddd;
        }
        header {
            text-align: center;
            margin-bottom: 25px;
        }
        header h1 {
            font-size: 18px;
            margin: 0;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        header h2 {
            font-size: 16px;
            font-weight: normal;
            margin: 5px 0 0 0;
        }
        .actions {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
            flex-wrap: wrap;
        }
        .btn {
            display: inline-block;
            background-color: #2c3e50;
            color: white;
            font-family: Arial, sans-serif;
            font-size: 14px;
            padding: 8px 16px;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            text-decoration: none;
        }
        .btn:hover {
            background-color: #1a252f;
        }
        .btn-outline {
            background-color: transparent;
            color: #2c3e50;
            border: 2px solid #2c3e50;
        }
        .btn-outline:hover {
            background-color: #f4f4f9;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            font-size: 11px;
            margin-bottom: 30px;
            table-layout: fixed;
        }
        th, td {
            border: 1px solid #444;
            padding: 4px 6px;
            text-align: left;
            vertical-align: top;
            word-wrap: break-word;
        }
        th {
            background-color: #d9d9d9;
            font-weight: bold;
        }
        tr:nth-child(even) {
            background-color: #f9f9f9;
        }
        .empty {
            text-align: center;
            padding: 40px;
            color: #666;
        }
        .count {
            margin-bottom: 10px;
            font-family: Arial, sans-serif;
            font-size: 14px;
        }
        .stats-section {
            margin-top: 40px;
        }
        .stats-section h3 {
            font-size: 16px;
            margin-bottom: 15px;
            color: #2c3e50;
            border-bottom: 2px solid #2c3e50;
            padding-bottom: 5px;
        }
        .chart-row {
            display: flex;
            flex-wrap: wrap;
            gap: 20px;
            margin-bottom: 30px;
        }
        .chart-col {
            flex: 1;
            min-width: 300px;
            background: #fff;
            padding: 15px;
            border: 1px solid #ddd;
            border-radius: 6px;
        }
        canvas {
            max-height: 300px;
        }
    </style>
</head>
<body>

<div class="container">
    <header>
        <h1>Survey Responses</h1>
        <h2>Aeronautical Meteorological Services</h2>
    </header>

    <div class="count"><strong>Total responses:</strong> {{ count }}</div>

    <div class="actions">
        <a href="/" class="btn">New Survey</a>
        <a href="/" class="btn btn-outline">Return to Survey</a>
        {% if records %}
        <a href="/download-csv" class="btn">Download CSV</a>
        {% endif %}
    </div>

    {% if records %}
    <table>
        <thead>
            <tr>
                <th>#</th>
                <th>Timestamp</th>
                <th>Organization Type</th>
                <th>Frequency</th>
                <th>Location</th>
                <th>Section B: Q4-Q8</th>
                <th>Section C: Q9-Q12</th>
                <th>Section D: Q13-Q15</th>
                <th>Section E: Q16-Q18</th>
                <th>Section F: Q19-Q22</th>
                <th>Section G/H: Q23-Q28</th>
            </tr>
        </thead>
        <tbody>
            {% for r in records %}
            <tr>
                <td>{{ loop.index }}</td>
                <td>{{ r.get('timestamp','') }}</td>
                <td>{{ r.get('organization_type','') }}</td>
                <td>{{ r.get('frequency_of_use','') }}</td>
                <td>{{ r.get('location_airport','') }}</td>
                <td>
                    {{ questions.q4 }}: {{ r.get('q4','') }}<br>
                    {{ questions.q5 }}: {{ r.get('q5','') }}<br>
                    {{ questions.q6 }}: {{ r.get('q6','') }}<br>
                    {{ questions.q7 }}: {{ r.get('q7','') }}<br>
                    {{ questions.q8 }}: {{ r.get('q8','') }}
                </td>
                <td>
                    {{ questions.q9 }}: {{ r.get('q9','') }}<br>
                    {{ questions.q10 }}: {{ r.get('q10','') }}<br>
                    {{ questions.q11 }}: {{ r.get('q11','') }}<br>
                    {{ questions.q12 }}: {{ r.get('q12','') }}
                </td>
                <td>
                    {{ questions.q13 }}: {{ r.get('q13','') }}<br>
                    {{ questions.q14 }}: {{ r.get('q14','') }}<br>
                    {{ questions.q15 }}: {{ r.get('q15','') }}
                </td>
                <td>
                    {{ questions.q16 }}: {{ r.get('q16','') }}<br>
                    {{ questions.q17 }}: {{ r.get('q17','') }}<br>
                    {{ questions.q18 }}: {{ r.get('q18','') }}
                </td>
                <td>
                    {{ questions.q19 }}: {{ r.get('q19','') }}<br>
                    {{ questions.q20 }}: {{ r.get('q20','') }}<br>
                    {{ questions.q21 }}: {{ r.get('q21','') }}<br>
                    {{ questions.q22 }}: {{ r.get('q22','') }}
                </td>
                <td>
                    {{ questions.q23_challenges }}: {{ r.get('q23_challenges','') }}<br>
                    {{ questions.q24_suggestions }}: {{ r.get('q24_suggestions','') }}<br>
                    {{ questions.q25_additional_comments }}: {{ r.get('q25_additional_comments','') }}<br>
                    {{ questions.q26_aware_of_improvements }}: {{ r.get('q26_aware_of_improvements','') }}<br>
                    {{ questions.q27_feedback_acted_upon }}: {{ r.get('q27_feedback_acted_upon','') }}<br>
                    {{ questions.q28_quality_commitment }}: {{ r.get('q28_quality_commitment','') }}
                </td>
            </tr>
            {% endfor %}
        </tbody>
    </table>
    {% else %}
    <div class="empty">No survey responses found.</div>
    {% endif %}

    {% if has_data %}
    <div class="stats-section">
        <h3>Statistics &amp; Charts</h3>

        <div class="chart-row">
            <div class="chart-col">
                <canvas id="orgChart"></canvas>
            </div>
            <div class="chart-col">
                <canvas id="freqChart"></canvas>
            </div>
        </div>

        <div class="chart-row">
            <div class="chart-col">
                <canvas id="locationChart"></canvas>
            </div>
            <div class="chart-col">
                <canvas id="avgRatingChart"></canvas>
            </div>
        </div>

        <div class="chart-row">
            <div class="chart-col">
                <canvas id="q26Chart"></canvas>
            </div>
            <div class="chart-col">
                <canvas id="q27Chart"></canvas>
            </div>
            <div class="chart-col">
                <canvas id="q28Chart"></canvas>
            </div>
        </div>
    </div>
    {% elif records %}
    <div class="empty">No statistical data available yet. Submit some responses first.</div>
    {% endif %}

</body>
</html>
<script>
try {
    const stats = JSON.parse('{{ stats_json | tojson }}');
    const s = stats || {};

    function safeKeys(obj) { return Object.keys(obj || {}); }
    function safeValues(obj) { return Object.values(obj || {}); }

    const orgLabels = safeKeys(s.org_types);
    const orgData = safeValues(s.org_types);
    const freqLabels = safeKeys(s.frequencies);
    const freqData = safeValues(s.frequencies);
    const locLabels = safeKeys(s.locations);
    const locData = safeValues(s.locations);

    const qLabels = [];
    const qData = [];
    for (let i = 4; i <= 22; i++) {
        const key = i.toString();
        const ratings = (s.ratings && s.ratings[key]) || {};
        let total = 0, sum = 0;
        for (let s2 = 1; s2 <= 5; s2++) {
            const v = ratings[String(s2)] || 0;
            total += v;
            sum += s2 * v;
        }
        qLabels.push('Q' + i);
        qData.push(total > 0 ? (sum / total).toFixed(2) : 0);
    }

    const q26Labels = safeKeys(s.q26);
    const q26Data = safeValues(s.q26);
    const q27Labels = safeKeys(s.q27);
    const q27Data = safeValues(s.q27);
    const q28Labels = safeKeys(s.q28);
    const q28Data = safeValues(s.q28);

    if (orgLabels.length > 0) {
        new Chart(document.getElementById('orgChart'), {
            type: 'bar',
            data: { labels: orgLabels, datasets: [{ label: 'Responses', data: orgData, backgroundColor: '#2c3e50' }] },
            options: { responsive: true, plugins: { title: { display: true, text: 'Responses by Organization Type' } } }
        });
    }
    if (freqLabels.length > 0) {
        new Chart(document.getElementById('freqChart'), {
            type: 'bar',
            data: { labels: freqLabels, datasets: [{ label: 'Responses', data: freqData, backgroundColor: '#34495e' }] },
            options: { responsive: true, plugins: { title: { display: true, text: 'Responses by Frequency of Use' } } }
        });
    }
    if (locLabels.length > 0) {
        new Chart(document.getElementById('locationChart'), {
            type: 'bar',
            data: { labels: locLabels, datasets: [{ label: 'Responses', data: locData, backgroundColor: '#4a6fa5' }] },
            options: { responsive: true, plugins: { title: { display: true, text: 'Top 10 Locations by Response Count' } } }
        });
    }
    if (qLabels.length > 0) {
        new Chart(document.getElementById('avgRatingChart'), {
            type: 'bar',
            data: { labels: qLabels, datasets: [{ label: 'Avg Rating', data: qData, backgroundColor: '#7f8c8d' }] },
            options: { responsive: true, plugins: { title: { display: true, text: 'Average Rating per Question (Q4-Q22)' } }, scales: { y: { beginAtZero: true, max: 5 } } }
        });
    }
    if (q26Labels.length > 0) {
        new Chart(document.getElementById('q26Chart'), {
            type: 'doughnut',
            data: { labels: q26Labels, datasets: [{ label: 'Q26', data: q26Data, backgroundColor: ['#2c3e50', '#34495e', '#95a5a6'] }] },
            options: { responsive: true, plugins: { title: { display: true, text: 'Q26: Aware of Service Improvements?' } } }
        });
    }
    if (q27Labels.length > 0) {
        new Chart(document.getElementById('q27Chart'), {
            type: 'doughnut',
            data: { labels: q27Labels, datasets: [{ label: 'Q27', data: q27Data, backgroundColor: ['#27ae60', '#f39c12', '#e74c3c', '#95a5a6'] }] },
            options: { responsive: true, plugins: { title: { display: true, text: 'Q27: Is Feedback Acted Upon?' } } }
        });
    }
    if (q28Labels.length > 0) {
        new Chart(document.getElementById('q28Chart'), {
            type: 'bar',
            data: { labels: q28Labels, datasets: [{ label: 'Q28', data: q28Data, backgroundColor: '#2c3e50' }] },
            options: { responsive: true, plugins: { title: { display: true, text: 'Q28: Quality Commitment Rating' } }, scales: { y: { beginAtZero: true } } }
        });
    }
} catch (e) {
    console.error('Chart error:', e);
}
</script>
"""

FIELDNAMES = [
    'timestamp', 'organization_type', 'frequency_of_use', 'location_airport',
    'q4', 'q5', 'q6', 'q7', 'q8',
    'q9', 'q10', 'q11', 'q12',
    'q13', 'q14', 'q15',
    'q16', 'q17', 'q18',
    'q19', 'q20', 'q21', 'q22',
    'q23_challenges', 'q24_suggestions', 'q25_additional_comments',
    'q26_aware_of_improvements', 'q27_feedback_acted_upon', 'q28_quality_commitment'
]

QUESTIONS = {
    'q4': 'Timeliness of meteorological information delivery',
    'q5': 'Accuracy of weather forecasts and reports',
    'q6': 'Clarity and ease of understanding of information',
    'q7': 'Availability of services when required',
    'q8': 'Reliability and consistency of services',
    'q9': 'Responsiveness of staff',
    'q10': 'Professionalism and competence',
    'q11': 'Effectiveness of communication channels',
    'q12': 'Accessibility of staff',
    'q13': 'Quality of METAR, TAF, SIGMET reports',
    'q14': 'Usefulness for operational decision-making',
    'q15': 'Adequacy of hazardous weather warnings',
    'q16': 'Reliability of dissemination systems',
    'q17': 'Ease of access (web/app/platforms)',
    'q18': 'Timeliness of updates',
    'q19': 'Overall satisfaction',
    'q20': 'Meeting operational needs',
    'q21': 'Likelihood to continue use',
    'q22': 'Likelihood to recommend',
    'q23_challenges': 'What challenges or issues have you experienced?',
    'q24_suggestions': 'Suggestions for improvement:',
    'q25_additional_comments': 'Additional comments:',
    'q26_aware_of_improvements': 'Are you aware of any service improvements in recent years?',
    'q27_feedback_acted_upon': 'Do you feel your feedback is considered and acted upon?',
    'q28_quality_commitment': 'Rate our commitment to quality improvement:',
}

def save_to_csv(data):
    file_exists = os.path.isfile(CSV_FILE)
    with open(CSV_FILE, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        if not file_exists:
            writer.writeheader()
        writer.writerow(data)

def save_response(data):
    if supabase:
        try:
            supabase.table('survey_responses').insert(data).execute()
            return
        except Exception as e:
            print(f"Supabase insert failed: {e}")
    save_to_csv(data)

def get_responses():
    if supabase:
        try:
            result = supabase.table('survey_responses').select('*').order('id', desc=True).execute()
            return result.data or []
        except Exception as e:
            print(f"Supabase fetch failed: {e}")
    return []

@app.route('/', methods=['GET', 'POST'])
def survey():
    if request.method == 'POST':
        org_type = request.form.get('org_type')
        if org_type == 'Other':
            other_detail = request.form.get('org_other_text', '').strip()
            org_type = f"Other: {other_detail}" if other_detail else "Other"

        entry = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'organization_type': org_type,
            'frequency_of_use': request.form.get('frequency'),
            'location_airport': request.form.get('location').strip(),
        }
        for i in range(4, 23):
            entry[f'q{i}'] = request.form.get(f'q{i}')
        entry['q23_challenges'] = request.form.get('q23', '').strip()
        entry['q24_suggestions'] = request.form.get('q24', '').strip()
        entry['q25_additional_comments'] = request.form.get('q25', '').strip()
        entry['q26_aware_of_improvements'] = request.form.get('q26')
        entry['q27_feedback_acted_upon'] = request.form.get('q27')
        entry['q28_quality_commitment'] = request.form.get('q28')
        save_response(entry)
        return redirect(url_for('thank_you'))

    return render_template_string(HTML_TEMPLATE)


@app.route('/thank-you')
def thank_you():
    return render_template_string(THANK_YOU_TEMPLATE)


@app.route('/records')
def records():
    rows = get_responses()
    stats = compute_stats(rows)
    stats_json = json.dumps(stats)
    has_data = bool(rows) and any(stats['org_types'].values()) if stats else False
    return render_template_string(RECORDS_TEMPLATE, records=rows, count=len(rows), stats=stats, stats_json=stats_json, has_data=has_data, questions=QUESTIONS)


@app.route('/download-csv')
def download_csv():
    rows = get_responses()
    if not rows:
        return "No data to download", 404

    output = []
    output.append(','.join(FIELDNAMES))
    for r in rows:
        row_values = []
        for field in FIELDNAMES:
            val = r.get(field, '')
            # Escape commas and quotes in CSV
            if val is None:
                val = ''
            val = str(val)
            if ',' in val or '"' in val or '\n' in val:
                val = '"' + val.replace('"', '""') + '"'
            row_values.append(val)
        output.append(','.join(row_values))

    csv_content = '\n'.join(output)
    return Response(
        csv_content,
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=survey_responses.csv'}
    )


def compute_stats(rows):
    stats = {
        'org_types': {},
        'frequencies': {},
        'locations': {},
        'ratings': {str(i): {str(s): 0 for s in range(1, 6)} for i in range(4, 23)},
        'q26': {},
        'q27': {},
        'q28': {},
    }
    for r in rows or []:
        ot = r.get('organization_type') or 'Not specified'
        stats['org_types'][ot] = stats['org_types'].get(ot, 0) + 1

        freq = r.get('frequency_of_use') or 'Not specified'
        stats['frequencies'][freq] = stats['frequencies'].get(freq, 0) + 1

        loc = r.get('location_airport') or 'Not specified'
        stats['locations'][loc] = stats['locations'].get(loc, 0) + 1

        for i in range(4, 23):
            val = r.get(f'q{i}')
            if val in ('1', '2', '3', '4', '5', 1, 2, 3, 4, 5):
                stats['ratings'][str(i)][str(val)] = stats['ratings'][str(i)].get(str(val), 0) + 1

        q26 = r.get('q26_aware_of_improvements') or 'Not specified'
        stats['q26'][q26] = stats['q26'].get(q26, 0) + 1

        q27 = r.get('q27_feedback_acted_upon') or 'Not specified'
        stats['q27'][q27] = stats['q27'].get(q27, 0) + 1

        q28 = r.get('q28_quality_commitment') or 'Not specified'
        stats['q28'][str(q28)] = stats['q28'].get(str(q28), 0) + 1

    # Top 10 locations
    stats['locations'] = dict(sorted(stats['locations'].items(), key=lambda x: x[1], reverse=True)[:10])
    return stats


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
