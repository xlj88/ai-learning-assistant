from flask import Blueprint
from app.api.endpoints import documents, chat, learning_plan, knowledge, auth, user_profile, learning_progress

blueprint = Blueprint('api', __name__)

blueprint.register_blueprint(auth.blueprint, url_prefix="/auth")
blueprint.register_blueprint(user_profile.blueprint, url_prefix="/user")
blueprint.register_blueprint(documents.blueprint, url_prefix="/documents")
blueprint.register_blueprint(chat.blueprint, url_prefix="/chat")
blueprint.register_blueprint(learning_plan.blueprint, url_prefix="/learning-plan", name="learning_plan_hyphen")
blueprint.register_blueprint(learning_plan.blueprint, url_prefix="/learning_plan", name="learning_plan_underscore")
blueprint.register_blueprint(learning_progress.blueprint, url_prefix="/learning-progress", name="learning_progress_hyphen")
blueprint.register_blueprint(learning_progress.blueprint, url_prefix="/learning_progress", name="learning_progress_underscore")
blueprint.register_blueprint(knowledge.blueprint, url_prefix="/knowledge")
