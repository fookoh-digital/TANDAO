# app/commands.py
import click
from app import create_app, db
from app.models import User, Team

def register_commands(app):
    @app.cli.command('create-admin')
    @click.argument('email')
    @click.argument('password')
    def create_admin(email, password):
        """Create an admin user"""
        admin = User.query.filter_by(email=email).first()
        if admin:
            click.echo('Admin user already exists')
            return
        
        admin = User(
            email=email,
            username='admin',
            is_admin=True
        )
        admin.set_password(password)
        db.session.add(admin)
        db.session.commit()
        click.echo(f'Admin user {email} created')

    @app.cli.command('init-tandao')
    def init_tandao():
        """Initialize TANDAO with default data"""
        # Create default team
        if not Team.query.first():
            team = Team(name='TANDAO Core Team')
            db.session.add(team)
            db.session.commit()
            click.echo('Default team created')