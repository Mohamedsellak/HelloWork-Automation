from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-this'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///hellowork.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Database Models
class SearchFilter(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    keywords = db.Column(db.String(200), nullable=False)
    location = db.Column(db.String(100))
    contract_type = db.Column(db.String(50), default='Alternance')
    radius = db.Column(db.Integer, default=0)
    sort_by = db.Column(db.String(50), default='relevance')
    time_filter = db.Column(db.String(10), default='w')  # h=24h, d=3days, w=week
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<SearchFilter {self.name}>'

class JobOffer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filter_id = db.Column(db.Integer, db.ForeignKey('search_filter.id'))
    offer_id = db.Column(db.String(100), unique=True)  # HelloWork's unique offer ID
    title = db.Column(db.String(200), nullable=False)
    company = db.Column(db.String(200))
    location = db.Column(db.String(100))
    description = db.Column(db.Text)  # Full job description
    application_url = db.Column(db.String(500))  # Direct or external application URL
    is_external = db.Column(db.Boolean, default=False)  # True if external, False if direct on HelloWork
    status = db.Column(db.String(50), default='new')  # new, applied, waiting, external, failed
    applied_at = db.Column(db.DateTime)  # When application was submitted
    discovered_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<JobOffer {self.title}>'

# Routes
@app.route('/')
def index():
    filters = SearchFilter.query.filter_by(is_active=True).all()
    recent_jobs = JobOffer.query.order_by(JobOffer.discovered_at.desc()).limit(10).all()
    
    # Statistics
    total_jobs = JobOffer.query.count()
    new_jobs = JobOffer.query.filter_by(status='new').count()
    applied_jobs = JobOffer.query.filter_by(status='applied').count()
    waiting_jobs = JobOffer.query.filter_by(status='waiting').count()
    external_jobs = JobOffer.query.filter_by(is_external=True, status='new').count()
    
    stats = {
        'total_jobs': total_jobs,
        'new_jobs': new_jobs,
        'applied_jobs': applied_jobs,
        'waiting_jobs': waiting_jobs,
        'external_jobs': external_jobs,
        'total_filters': SearchFilter.query.filter_by(is_active=True).count()
    }
    
    return render_template('index.html', filters=filters, recent_jobs=recent_jobs, stats=stats)

@app.route('/filters')
def filters():
    filters = SearchFilter.query.all()
    return render_template('filters.html', filters=filters)

@app.route('/filter/new', methods=['GET', 'POST'])
def new_filter():
    if request.method == 'POST':
        # Handle radius - convert empty string to 0
        radius_value = request.form.get('radius', '0')
        radius = int(radius_value) if radius_value else 0
        
        filter_obj = SearchFilter(
            name=request.form['name'],
            keywords=request.form['keywords'],
            location=request.form.get('location', ''),
            contract_type=request.form.get('contract_type', 'Alternance'),
            radius=radius,
            sort_by=request.form.get('sort_by', 'relevance'),
            time_filter=request.form.get('time_filter', 'w'),
            is_active=request.form.get('is_active') == 'on'
        )
        db.session.add(filter_obj)
        db.session.commit()
        flash('Filter created successfully!', 'success')
        return redirect(url_for('filters'))
    
    return render_template('filter_form.html')

@app.route('/filter/<int:id>/edit', methods=['GET', 'POST'])
def edit_filter(id):
    filter_obj = SearchFilter.query.get_or_404(id)
    
    if request.method == 'POST':
        # Handle radius - convert empty string to 0
        radius_value = request.form.get('radius', '0')
        radius = int(radius_value) if radius_value else 0
        
        filter_obj.name = request.form['name']
        filter_obj.keywords = request.form['keywords']
        filter_obj.location = request.form.get('location', '')
        filter_obj.contract_type = request.form.get('contract_type', 'Alternance')
        filter_obj.radius = radius
        filter_obj.sort_by = request.form.get('sort_by', 'relevance')
        filter_obj.time_filter = request.form.get('time_filter', 'w')
        filter_obj.is_active = request.form.get('is_active') == 'on'
        
        db.session.commit()
        flash('Filter updated successfully!', 'success')
        return redirect(url_for('filters'))
    
    return render_template('filter_form.html', filter=filter_obj)

@app.route('/filter/<int:id>/delete', methods=['POST'])
def delete_filter(id):
    filter_obj = SearchFilter.query.get_or_404(id)
    db.session.delete(filter_obj)
    db.session.commit()
    flash('Filter deleted successfully!', 'success')
    return redirect(url_for('filters'))

@app.route('/filter/<int:id>/toggle', methods=['POST'])
def toggle_filter(id):
    filter_obj = SearchFilter.query.get_or_404(id)
    filter_obj.is_active = not filter_obj.is_active
    db.session.commit()
    return jsonify({'success': True, 'is_active': filter_obj.is_active})

@app.route('/jobs')
def jobs():
    jobs = JobOffer.query.order_by(JobOffer.discovered_at.desc()).all()
    return render_template('jobs.html', jobs=jobs)

@app.route('/job/<int:id>')
def job_detail(id):
    job = JobOffer.query.get_or_404(id)
    return render_template('job_detail.html', job=job)

@app.route('/scrape', methods=['POST'])
def scrape():
    from scraper import scrape_hellowork
    
    active_filters = SearchFilter.query.filter_by(is_active=True).all()
    
    if not active_filters:
        flash('No active filters found!', 'warning')
        return redirect(url_for('index'))
    
    total_new_jobs = 0
    for filter_obj in active_filters:
        # Scraper now automatically detects all pages dynamically
        new_jobs = scrape_hellowork(filter_obj)
        total_new_jobs += new_jobs
    
    flash(f'Scraping completed! Found {total_new_jobs} new job offers.', 'success')
    return redirect(url_for('jobs'))

@app.route('/auto-apply', methods=['POST'])
def auto_apply():
    from automation import auto_apply_direct_jobs
    
    # Get all new jobs that are direct applications (not external)
    direct_jobs = JobOffer.query.filter_by(status='new', is_external=False).all()
    
    if not direct_jobs:
        flash('No direct applications to process!', 'info')
        return redirect(url_for('index'))
    
    result = auto_apply_direct_jobs(direct_jobs)
    
    flash(f'Automation completed! Applied: {result["applied"]}, Waiting: {result["waiting"]}, Failed: {result["failed"]}', 'success')
    return redirect(url_for('jobs'))

@app.route('/job/<int:id>/mark-applied', methods=['POST'])
def mark_applied(id):
    job = JobOffer.query.get_or_404(id)
    job.status = 'applied'
    job.applied_at = datetime.utcnow()
    db.session.commit()
    flash(f'Marked "{job.title}" as applied!', 'success')
    return redirect(url_for('jobs'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
