"""
Configuration Management for Distributed Timetable Generator
"""

import os
import yaml
from typing import Dict, Any, Optional
from pathlib import Path

class Config:
    """Configuration management class"""
    
    def __init__(self, env: str = "development"):
        self.env = env
        self.config_dir = Path(__file__).parent
        self.project_root = self.config_dir.parent
        self._config = {}
        self._load_config()
    
    def _load_config(self):
        """Load configuration from files and environment variables"""
        # Load YAML configuration
        yaml_file = self.config_dir / "app.yaml"
        if yaml_file.exists():
            with open(yaml_file, 'r') as f:
                self._config = yaml.safe_load(f)
        
        # Load environment-specific configuration
        env_file = self.config_dir / f".env.{self.env}"
        if env_file.exists():
            with open(env_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        key, value = line.split('=', 1)
                        os.environ[key] = value.strip('"\'')
        
        # Override with environment variables
        self._override_with_env()
    
    def _override_with_env(self):
        """Override configuration with environment variables"""
        env_mappings = {
            'AUTH_PORT': ['services', 'auth', 'port'],
            'TIMETABLE_PORT': ['services', 'timetable', 'port'],
            'ANALYTICS_PORT': ['services', 'analytics', 'port'],
            'FRONTEND_PORT': ['services', 'frontend', 'port'],
            'JWT_SECRET_KEY': ['security', 'jwt', 'secret_key'],
            'JWT_ALGORITHM': ['security', 'jwt', 'algorithm'],
            'JWT_EXPIRATION_MINUTES': ['security', 'jwt', 'expiration_minutes'],
            'LOG_LEVEL': ['logging', 'level'],
            'LOG_FORMAT': ['logging', 'format'],
            'REDIS_HOST': ['cache', 'host'],
            'REDIS_PORT': ['cache', 'port'],
            'DB_HOST': ['database', 'host'],
            'DB_PORT': ['database', 'port'],
            'DB_NAME': ['database', 'name'],
            'DB_USERNAME': ['database', 'username'],
            'DB_PASSWORD': ['database', 'password'],
        }
        
        for env_var, config_path in env_mappings.items():
            value = os.getenv(env_var)
            if value is not None:
                self._set_nested_value(config_path, value)
    
    def _set_nested_value(self, path: list, value: Any):
        """Set nested configuration value"""
        current = self._config
        for key in path[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        
        # Convert to appropriate type
        if value.isdigit():
            value = int(value)
        elif value.replace('.', '').isdigit():
            value = float(value)
        elif value.lower() in ('true', 'false'):
            value = value.lower() == 'true'
        elif value.startswith('[') and value.endswith(']'):
            # Parse list
            value = value[1:-1].split(',')
        
        current[path[-1]] = value
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        keys = key.split('.')
        current = self._config
        
        for k in keys:
            if isinstance(current, dict) and k in current:
                current = current[k]
            else:
                return default
        
        return current
    
    def get_service_config(self, service_name: str) -> Dict[str, Any]:
        """Get service-specific configuration"""
        return self.get(f'services.{service_name}', {})
    
    def get_database_config(self) -> Dict[str, Any]:
        """Get database configuration"""
        return self.get('database', {})
    
    def get_security_config(self) -> Dict[str, Any]:
        """Get security configuration"""
        return self.get('security', {})
    
    def get_logging_config(self) -> Dict[str, Any]:
        """Get logging configuration"""
        return self.get('logging', {})
    
    def get_cache_config(self) -> Dict[str, Any]:
        """Get cache configuration"""
        return self.get('cache', {})
    
    def get_monitoring_config(self) -> Dict[str, Any]:
        """Get monitoring configuration"""
        return self.get('monitoring', {})
    
    def is_development(self) -> bool:
        """Check if running in development mode"""
        return self.env == 'development'
    
    def is_production(self) -> bool:
        """Check if running in production mode"""
        return self.env == 'production'
    
    def get_database_url(self) -> str:
        """Get database URL"""
        db_config = self.get_database_config()
        if db_config.get('type') == 'postgresql':
            return f"postgresql://{db_config['username']}:{db_config['password']}@{db_config['host']}:{db_config['port']}/{db_config['name']}"
        else:
            return f"sqlite:///{self.project_root}/timetable.db"
    
    def get_auth_database_url(self) -> str:
        """Get auth database URL"""
        db_config = self.get_database_config()
        if db_config.get('type') == 'postgresql':
            return f"postgresql://{db_config['username']}:{db_config['password']}@{db_config['host']}:{db_config['port']}/auth"
        else:
            return f"sqlite:///{self.project_root}/auth.db"
    
    def get_jwt_config(self) -> Dict[str, Any]:
        """Get JWT configuration"""
        return self.get('security.jwt', {})
    
    def get_cors_config(self) -> Dict[str, Any]:
        """Get CORS configuration"""
        return self.get('security.cors', {})
    
    def get_rate_limit_config(self) -> Dict[str, Any]:
        """Get rate limiting configuration"""
        return self.get('security.rate_limiting', {})
    
    def get_redis_url(self) -> str:
        """Get Redis URL"""
        cache_config = self.get_cache_config()
        return f"redis://{cache_config['host']}:{cache_config['port']}/{cache_config['db']}"
    
    def get_email_config(self) -> Dict[str, Any]:
        """Get email configuration"""
        return self.get('email', {})
    
    def get_storage_config(self) -> Dict[str, Any]:
        """Get storage configuration"""
        return self.get('storage', {})
    
    def get_performance_config(self) -> Dict[str, Any]:
        """Get performance configuration"""
        return self.get('performance', {})
    
    def get_feature_flags(self) -> Dict[str, bool]:
        """Get feature flags"""
        return self.get('feature_flags', {})
    
    def is_feature_enabled(self, feature: str) -> bool:
        """Check if feature is enabled"""
        flags = self.get_feature_flags()
        return flags.get(feature, False)
    
    def to_dict(self) -> Dict[str, Any]:
        """Return full configuration as dictionary"""
        return self._config.copy()

# Global configuration instance
config = Config(os.getenv('ENVIRONMENT', 'development'))
