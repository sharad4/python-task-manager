"""
User Database Model
===================
Defines the User table schema and relationships.

Why this structure:
- Follows enterprise security best practices
- Includes audit fields (created_at, updated_at)
- Supports soft deletion (is_active instead of hard delete)
- Prepared for role-based access control (RBAC)

Key Features:
1. Password security: Never stores plain passwords
2. Email verification: Optional but prepared
3. Timestamps: Track creation and modifications
4. Relationships: Links to tasks and projects
"""

from datetime import datetime
from typing import List

from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.base import Base


class User(Base):
    """
    User model for authentication and user management.
    
    Table structure:
    - Primary key: id (auto-increment integer)
    - Unique constraints: email (one email per user)
    - Indexes: email (for fast lookups during login)
    
    Why these fields:
    
    id: Integer primary key
        - Auto-increments for each new user
        - Used as foreign key in related tables
        - Simple and performant for joins
    
    email: Unique string
        - Used for login (username)
        - Must be unique across all users
        - Validated before storage
        - Indexed for fast authentication queries
    
    full_name: Optional string
        - Display name for UI
        - Can be updated by user
        - Nullable (not required)
    
    hashed_password: String
        - Never stores plain password (security!)
        - Stores bcrypt hash of password
        - Includes salt for additional security
        - One-way encryption (can't reverse to get password)
    
    is_active: Boolean
        - Soft deletion flag
        - Why: Keep user data but prevent access
        - Default True (new users are active)
        - Set to False instead of deleting user
        - Allows reactivation if needed
    
    is_superuser: Boolean
        - Admin privileges flag
        - Default False (regular user)
        - When True: Has all permissions
        - Used for admin panel access
    
    is_verified: Boolean
        - Email verification status
        - Default False until email confirmed
        - Can gate features behind verification
        - Improves account security
    
    created_at: Timestamp
        - When user registered
        - Auto-set on insert
        - Never changes
        - Useful for analytics (user growth)
    
    updated_at: Timestamp
        - Last profile update
        - Auto-updates on any change
        - Tracks user activity
        - Useful for "last seen" features
    
    Relationships explained:
    
    tasks: One-to-Many with Task
        - One user can have many tasks
        - Cascade delete: If user deleted, delete their tasks
        - Back-populates: Task.owner links back here
        - Lazy loading: Tasks loaded only when accessed
    
    owned_projects: One-to-Many with Project
        - One user can own many projects
        - Cascade delete: If user deleted, delete their projects
        - Distinguishes between owner and members
    
    projects: Many-to-Many with Project
        - One user can be member of many projects
        - One project can have many members
        - Separate from ownership
        - Uses association table (project_members)
    """
    
    __tablename__ = "users"
    
    # =========================================================================
    # Primary Key
    # =========================================================================
    id = Column(
        Integer,
        primary_key=True,
        index=True,
        comment="Unique user identifier"
    )
    
    # =========================================================================
    # Authentication Fields
    # =========================================================================
    email = Column(
        String(255),
        unique=True,
        index=True,  # Index for fast login queries
        nullable=False,
        comment="User's email address (used for login)"
    )
    
    hashed_password = Column(
        String(255),
        nullable=False,
        comment="Bcrypt hashed password (never plain text!)"
    )
    
    # =========================================================================
    # Profile Fields
    # =========================================================================
    full_name = Column(
        String(255),
        nullable=True,
        comment="User's display name"
    )
    
    # =========================================================================
    # Status Flags
    # =========================================================================
    is_active = Column(
        Boolean,
        default=True,
        nullable=False,
        comment="False = soft deleted user"
    )
    
    is_superuser = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="True = admin with all permissions"
    )
    
    is_verified = Column(
        Boolean,
        default=False,
        nullable=False,
        comment="Email verification status"
    )
    
    # =========================================================================
    # Audit Timestamps
    # =========================================================================
    # Why server_default: Ensures timestamp even if not provided
    # Why onupdate: Auto-updates on any change
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),  # SQL function for current time
        nullable=False,
        comment="When user account was created"
    )
    
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),  # Auto-update on modification
        nullable=False,
        comment="Last time user profile was updated"
    )
    
    # =========================================================================
    # Relationships
    # =========================================================================
    # Why relationships: Easy navigation between related objects
    # How to use: user.tasks returns all tasks owned by user
    
    # Tasks owned by this user
    tasks = relationship(
        "Task",
        back_populates="owner",
        cascade="all, delete-orphan",  # Delete tasks when user deleted
        lazy="selectin"  # Load tasks with user (N+1 query prevention)
    )
    
    # Projects owned by this user
    owned_projects = relationship(
        "Project",
        back_populates="owner",
        foreign_keys="Project.owner_id",
        cascade="all, delete-orphan"
    )
    
    # Projects user is a member of (Many-to-Many)
    # Loaded through project_members association table
    projects = relationship(
        "Project",
        secondary="project_members",
        back_populates="members",
        lazy="selectin"
    )
    
    # =========================================================================
    # Model Methods
    # =========================================================================
    def __repr__(self) -> str:
        """String representation for debugging."""
        return f"<User(id={self.id}, email={self.email})>"
    
    def to_dict(self) -> dict:
        """
        Convert model to dictionary.
        
        Why: Easy serialization for API responses
        When: Converting to Pydantic schema
        Note: Excludes hashed_password for security
        """
        return {
            "id": self.id,
            "email": self.email,
            "full_name": self.full_name,
            "is_active": self.is_active,
            "is_superuser": self.is_superuser,
            "is_verified": self.is_verified,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
