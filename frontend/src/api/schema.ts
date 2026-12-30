/**
 * This file was auto-generated from backend/openapi.json.
 * Do not make direct changes to the file.
 * Run `npm run generate:api` to regenerate.
 */

export interface paths {
    "/api/activity/activities": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Scope the declared queryset to the authenticated resource owner. */
        get: operations["activity_activities_list"];
        put?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        post: operations["activity_activities_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/activity/activities/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Scope the declared queryset to the authenticated resource owner. */
        get: operations["activity_activities_retrieve"];
        /** @description Scope the declared queryset to the authenticated resource owner. */
        put: operations["activity_activities_update"];
        post?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        delete: operations["activity_activities_destroy"];
        options?: never;
        head?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        patch: operations["activity_activities_partial_update"];
        trace?: never;
    };
    "/api/audit/events/": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Expose audit events only to their owner, never for editing. */
        get: operations["audit_events_list"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/audit/events/{id}/": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Expose audit events only to their owner, never for editing. */
        get: operations["audit_events_retrieve"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/auth/csrf": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get a CSRF token and set the CSRF cookie */
        get: operations["auth_csrf_retrieve"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/auth/delete-account": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Delete the authenticated account and its personal data */
        post: operations["auth_delete_account_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/auth/login": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Start a session and rotate the CSRF token */
        post: operations["auth_login_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/auth/logout": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** End the current session */
        post: operations["auth_logout_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/auth/me": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get the authenticated user */
        get: operations["auth_me_retrieve"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/availability-exceptions": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Manage the days in which a location or a piece of equipment is unavailable. */
        get: operations["availability_exceptions_list"];
        put?: never;
        /** @description Manage the days in which a location or a piece of equipment is unavailable. */
        post: operations["availability_exceptions_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/availability-exceptions/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Manage the days in which a location or a piece of equipment is unavailable. */
        get: operations["availability_exceptions_retrieve"];
        /** @description Manage the days in which a location or a piece of equipment is unavailable. */
        put: operations["availability_exceptions_update"];
        post?: never;
        /** @description Manage the days in which a location or a piece of equipment is unavailable. */
        delete: operations["availability_exceptions_destroy"];
        options?: never;
        head?: never;
        /** @description Manage the days in which a location or a piece of equipment is unavailable. */
        patch: operations["availability_exceptions_partial_update"];
        trace?: never;
    };
    "/api/availability-windows": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Manage the weekly hours in which a location or a piece of equipment is available. */
        get: operations["availability_windows_list"];
        put?: never;
        /** @description Manage the weekly hours in which a location or a piece of equipment is available. */
        post: operations["availability_windows_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/availability-windows/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Manage the weekly hours in which a location or a piece of equipment is available. */
        get: operations["availability_windows_retrieve"];
        /** @description Manage the weekly hours in which a location or a piece of equipment is available. */
        put: operations["availability_windows_update"];
        post?: never;
        /** @description Manage the weekly hours in which a location or a piece of equipment is available. */
        delete: operations["availability_windows_destroy"];
        options?: never;
        head?: never;
        /** @description Manage the weekly hours in which a location or a piece of equipment is available. */
        patch: operations["availability_windows_partial_update"];
        trace?: never;
    };
    "/api/climbing/sessions": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Scope the declared queryset to the authenticated resource owner. */
        get: operations["climbing_sessions_list"];
        put?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        post: operations["climbing_sessions_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/climbing/sessions/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Scope the declared queryset to the authenticated resource owner. */
        get: operations["climbing_sessions_retrieve"];
        /** @description Scope the declared queryset to the authenticated resource owner. */
        put: operations["climbing_sessions_update"];
        post?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        delete: operations["climbing_sessions_destroy"];
        options?: never;
        head?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        patch: operations["climbing_sessions_partial_update"];
        trace?: never;
    };
    "/api/consents": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get the current consent notices and the athlete's consent states */
        get: operations["consents_list"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/consents/grant": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Grant consent to the displayed version of a notice */
        post: operations["consents_grant_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/consents/revoke": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Revoke consent for a purpose */
        post: operations["consents_revoke_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/equipment-items": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Manage the equipment that the authenticated athlete has at each location. */
        get: operations["equipment_items_list"];
        put?: never;
        /** @description Manage the equipment that the authenticated athlete has at each location. */
        post: operations["equipment_items_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/equipment-items/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Manage the equipment that the authenticated athlete has at each location. */
        get: operations["equipment_items_retrieve"];
        /** @description Manage the equipment that the authenticated athlete has at each location. */
        put: operations["equipment_items_update"];
        post?: never;
        /** @description Manage the equipment that the authenticated athlete has at each location. */
        delete: operations["equipment_items_destroy"];
        options?: never;
        head?: never;
        /** @description Manage the equipment that the authenticated athlete has at each location. */
        patch: operations["equipment_items_partial_update"];
        trace?: never;
    };
    "/api/equipment-types": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Expose the catalog and let athletes manage the types that only they can see. */
        get: operations["equipment_types_list"];
        put?: never;
        /** @description Expose the catalog and let athletes manage the types that only they can see. */
        post: operations["equipment_types_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/equipment-types/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Expose the catalog and let athletes manage the types that only they can see. */
        get: operations["equipment_types_retrieve"];
        /** @description Expose the catalog and let athletes manage the types that only they can see. */
        put: operations["equipment_types_update"];
        post?: never;
        /** @description Expose the catalog and let athletes manage the types that only they can see. */
        delete: operations["equipment_types_destroy"];
        options?: never;
        head?: never;
        /** @description Expose the catalog and let athletes manage the types that only they can see. */
        patch: operations["equipment_types_partial_update"];
        trace?: never;
    };
    "/api/exercises": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List exercises */
        get: operations["exercises_list"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/health": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Check PostgreSQL and Redis readiness */
        get: operations["health_retrieve"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/locations": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Scope the declared queryset to the authenticated resource owner. */
        get: operations["locations_list"];
        put?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        post: operations["locations_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/locations/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Scope the declared queryset to the authenticated resource owner. */
        get: operations["locations_retrieve"];
        /** @description Scope the declared queryset to the authenticated resource owner. */
        put: operations["locations_update"];
        post?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        delete: operations["locations_destroy"];
        options?: never;
        head?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        patch: operations["locations_partial_update"];
        trace?: never;
    };
    "/api/privacy/exports": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Request a personal data export */
        post: operations["privacy_exports_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/privacy/exports/{export_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Check an export and obtain a fresh download URL when ready */
        get: operations["privacy_exports_retrieve"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/privacy/exports/{export_id}/download": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Download the personal data export as a JSON attachment */
        get: operations["privacy_exports_download_retrieve"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/profile": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get the authenticated athlete's basic profile */
        get: operations["profile_retrieve"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        /**
         * Create or update the authenticated athlete's basic profile
         * @description Send canonical units. Omitted fields retain their values. Send null to mark a field as unknown.
         */
        patch: operations["profile_partial_update"];
        trace?: never;
    };
    "/api/profile/capabilities": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * Get the authenticated athlete's capability profile
         * @description One entry per catalog dimension, in catalog order. The profile has no overall fitness classification. A dimension without records appears explicitly with status unknown and a null current value. The value in force of a dimension is the record with the strongest evidence: measured records first, then self-reported, imported and calculated ones, then estimated, AI-inferred and unknown ones. Within the same tier the latest date wins, and on the same date the latest registration wins.
         */
        get: operations["profile_capabilities_list"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/profile/capabilities/measurements": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * List the authenticated athlete's capability measurements
         * @description Chronological history of the records kept for the athlete, including the ones that are no longer in force.
         */
        get: operations["profile_capabilities_measurements_list"];
        put?: never;
        /**
         * Record a capability measurement for the authenticated athlete
         * @description Each record adds to the history of its dimension. The value in force of a dimension is the record with the strongest evidence: measured records first, then self-reported, imported and calculated ones, then estimated, AI-inferred and unknown ones. Within the same tier the latest date wins, and on the same date the latest registration wins.
         */
        post: operations["profile_capabilities_measurements_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/profile/exercise-preferences": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List the authenticated athlete's exercise preferences and exclusions */
        get: operations["profile_exercise_preferences_list"];
        put?: never;
        /** Mark an exercise or movement pattern as preferred or excluded */
        post: operations["profile_exercise_preferences_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/profile/exercise-preferences/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get an exercise preference or exclusion */
        get: operations["profile_exercise_preferences_retrieve"];
        put?: never;
        post?: never;
        /** Remove an exercise preference or exclusion */
        delete: operations["profile_exercise_preferences_destroy"];
        options?: never;
        head?: never;
        /** Change an exercise preference or exclusion */
        patch: operations["profile_exercise_preferences_partial_update"];
        trace?: never;
    };
    "/api/profile/goals": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List the authenticated athlete's goals and history */
        get: operations["profile_goals_list"];
        put?: never;
        /** Create an active athletic goal */
        post: operations["profile_goals_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/profile/goals/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        /**
         * Update an athletic goal or change its status
         * @description Omitted fields retain their values. Closed goals remain in history.
         */
        patch: operations["profile_goals_partial_update"];
        trace?: never;
    };
    "/api/profile/injuries": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List the authenticated athlete's injury history */
        get: operations["profile_injuries_list"];
        put?: never;
        /** Record an injury and its movement restrictions */
        post: operations["profile_injuries_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/profile/injuries/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get an injury from the authenticated athlete's history */
        get: operations["profile_injuries_retrieve"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        /** Update an injury or change its status */
        patch: operations["profile_injuries_partial_update"];
        trace?: never;
    };
    "/api/profile/measurements": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /**
         * List the authenticated athlete's body measurements
         * @description Results are chronological. Date range bounds are inclusive.
         */
        get: operations["profile_measurements_list"];
        put?: never;
        /**
         * Record a body weight measurement
         * @description Send canonical units. Existing measurements are never overwritten.
         */
        post: operations["profile_measurements_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/profile/preferences": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get the authenticated athlete's preferences */
        get: operations["profile_preferences_retrieve"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        /** Update the authenticated athlete's preferences */
        patch: operations["profile_preferences_partial_update"];
        trace?: never;
    };
    "/api/schedule/constraints": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Scope the declared queryset to the authenticated resource owner. */
        get: operations["schedule_constraints_list"];
        put?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        post: operations["schedule_constraints_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/schedule/constraints/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Scope the declared queryset to the authenticated resource owner. */
        get: operations["schedule_constraints_retrieve"];
        /** @description Scope the declared queryset to the authenticated resource owner. */
        put: operations["schedule_constraints_update"];
        post?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        delete: operations["schedule_constraints_destroy"];
        options?: never;
        head?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        patch: operations["schedule_constraints_partial_update"];
        trace?: never;
    };
    "/api/schedule/free-time": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description When the athlete can still train on a date. */
        get: operations["schedule_free_time_retrieve"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/schedule/occasional-activities": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Scope the declared queryset to the authenticated resource owner. */
        get: operations["schedule_occasional_activities_list"];
        put?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        post: operations["schedule_occasional_activities_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/schedule/occasional-activities/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Scope the declared queryset to the authenticated resource owner. */
        get: operations["schedule_occasional_activities_retrieve"];
        /** @description Scope the declared queryset to the authenticated resource owner. */
        put: operations["schedule_occasional_activities_update"];
        post?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        delete: operations["schedule_occasional_activities_destroy"];
        options?: never;
        head?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        patch: operations["schedule_occasional_activities_partial_update"];
        trace?: never;
    };
    "/api/schedule/occurrences": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description The schedule of a range of dates, with temporary modifications applied. */
        get: operations["schedule_occurrences_list"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/schedule/recurring-activities": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Scope the declared queryset to the authenticated resource owner. */
        get: operations["schedule_recurring_activities_list"];
        put?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        post: operations["schedule_recurring_activities_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/schedule/recurring-activities/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Scope the declared queryset to the authenticated resource owner. */
        get: operations["schedule_recurring_activities_retrieve"];
        /** @description Scope the declared queryset to the authenticated resource owner. */
        put: operations["schedule_recurring_activities_update"];
        post?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        delete: operations["schedule_recurring_activities_destroy"];
        options?: never;
        head?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        patch: operations["schedule_recurring_activities_partial_update"];
        trace?: never;
    };
    "/api/schedule/temporary-modifications": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Scope the declared queryset to the authenticated resource owner. */
        get: operations["schedule_temporary_modifications_list"];
        put?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        post: operations["schedule_temporary_modifications_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/schedule/temporary-modifications/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Scope the declared queryset to the authenticated resource owner. */
        get: operations["schedule_temporary_modifications_retrieve"];
        /** @description Scope the declared queryset to the authenticated resource owner. */
        put: operations["schedule_temporary_modifications_update"];
        post?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        delete: operations["schedule_temporary_modifications_destroy"];
        options?: never;
        head?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        patch: operations["schedule_temporary_modifications_partial_update"];
        trace?: never;
    };
    "/api/training/plans": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Scope the declared queryset to the authenticated resource owner. */
        get: operations["training_plans_list"];
        put?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        post: operations["training_plans_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/training/plans/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Scope the declared queryset to the authenticated resource owner. */
        get: operations["training_plans_retrieve"];
        /** @description Scope the declared queryset to the authenticated resource owner. */
        put: operations["training_plans_update"];
        post?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        delete: operations["training_plans_destroy"];
        options?: never;
        head?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        patch: operations["training_plans_partial_update"];
        trace?: never;
    };
    "/api/training/plans/{id}/activate": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** @description Activate the plan and archive the one that was active. */
        post: operations["training_plans_activate_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/training/plans/{plan_pk}/phases": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description The phases of a plan as a flat list; `parent` gives the nesting. */
        get: operations["training_plans_phases_list"];
        put?: never;
        /** @description The phases of a plan as a flat list; `parent` gives the nesting. */
        post: operations["training_plans_phases_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/training/plans/{plan_pk}/phases/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description The phases of a plan as a flat list; `parent` gives the nesting. */
        get: operations["training_plans_phases_retrieve"];
        /** @description The phases of a plan as a flat list; `parent` gives the nesting. */
        put: operations["training_plans_phases_update"];
        post?: never;
        /** @description The phases of a plan as a flat list; `parent` gives the nesting. */
        delete: operations["training_plans_phases_destroy"];
        options?: never;
        head?: never;
        /** @description The phases of a plan as a flat list; `parent` gives the nesting. */
        patch: operations["training_plans_phases_partial_update"];
        trace?: never;
    };
    "/api/training/plans/{plan_pk}/sessions": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description The sessions of a plan by date, with their exercises. */
        get: operations["training_plans_sessions_list"];
        put?: never;
        /** @description The sessions of a plan by date, with their exercises. */
        post: operations["training_plans_sessions_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/training/plans/{plan_pk}/sessions/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description The sessions of a plan by date, with their exercises. */
        get: operations["training_plans_sessions_retrieve"];
        /** @description The sessions of a plan by date, with their exercises. */
        put: operations["training_plans_sessions_update"];
        post?: never;
        /** @description The sessions of a plan by date, with their exercises. */
        delete: operations["training_plans_sessions_destroy"];
        options?: never;
        head?: never;
        /** @description The sessions of a plan by date, with their exercises. */
        patch: operations["training_plans_sessions_partial_update"];
        trace?: never;
    };
    "/api/training/plans/{plan_pk}/sessions/{session_pk}/prescriptions": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description The exercises of a planned session, in the order to perform them. */
        get: operations["training_plans_sessions_prescriptions_list"];
        put?: never;
        /** @description The exercises of a planned session, in the order to perform them. */
        post: operations["training_plans_sessions_prescriptions_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/training/plans/{plan_pk}/sessions/{session_pk}/prescriptions/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description The exercises of a planned session, in the order to perform them. */
        get: operations["training_plans_sessions_prescriptions_retrieve"];
        /** @description The exercises of a planned session, in the order to perform them. */
        put: operations["training_plans_sessions_prescriptions_update"];
        post?: never;
        /** @description The exercises of a planned session, in the order to perform them. */
        delete: operations["training_plans_sessions_prescriptions_destroy"];
        options?: never;
        head?: never;
        /** @description The exercises of a planned session, in the order to perform them. */
        patch: operations["training_plans_sessions_prescriptions_partial_update"];
        trace?: never;
    };
    "/api/training/plans/{plan_pk}/sessions/{session_pk}/prescriptions/order": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        /** @description Set the block and order of every exercise of the session. */
        put: operations["training_plans_sessions_prescriptions_order_update"];
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/training/sessions": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Scope the declared queryset to the authenticated resource owner. */
        get: operations["training_sessions_list"];
        put?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        post: operations["training_sessions_create"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/training/sessions/{id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** @description Scope the declared queryset to the authenticated resource owner. */
        get: operations["training_sessions_retrieve"];
        /** @description Scope the declared queryset to the authenticated resource owner. */
        put: operations["training_sessions_update"];
        post?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        delete: operations["training_sessions_destroy"];
        options?: never;
        head?: never;
        /** @description Scope the declared queryset to the authenticated resource owner. */
        patch: operations["training_sessions_partial_update"];
        trace?: never;
    };
}
export type webhooks = Record<string, never>;
export interface components {
    schemas: {
        AccountDeletion: {
            password: string;
        };
        /**
         * @description * `climbing` - Climbing
         *     * `strength` - Strength
         *     * `cardio` - Cardio
         *     * `other_sport` - Other sport
         *     * `rest` - Rest
         * @enum {string}
         */
        ActivityTypeEnum: "climbing" | "strength" | "cardio" | "other_sport" | "rest";
        AthleteGoal: {
            readonly id: number;
            /** @description Category chosen by the athlete. */
            type: string;
            description: string;
            /** @description Optional observable success metric represented as JSON. */
            target_metric?: unknown;
            priority?: components["schemas"]["PriorityEnum"];
            /**
             * Format: date
             * @description Optional target date in YYYY-MM-DD format.
             */
            target_date?: string | null;
            readonly status: components["schemas"]["StatusD7aEnum"];
            /** Format: date-time */
            readonly status_changed_at: string;
            /** Format: date-time */
            readonly created_at: string;
            /** Format: date-time */
            readonly updated_at: string;
        };
        AthleteGoalConflict: {
            detail: string;
            code: string;
            limit: number;
        };
        AthletePreferences: {
            language?: components["schemas"]["LanguageEnum"];
            time_zone?: string;
            unit_system?: components["schemas"]["UnitSystemEnum"];
            boulder_grade_system?: components["schemas"]["BoulderGradeSystemEnum"];
            sport_grade_system?: components["schemas"]["SportGradeSystemEnum"];
        };
        AthleteProfile: {
            display_name?: string | null;
            /** Format: date */
            birth_date?: string | null;
            /**
             * Format: decimal
             * @description Height in meters.
             */
            height_m?: string | null;
            /**
             * Format: decimal
             * @description Body mass in kilograms.
             */
            weight_kg?: string | null;
            /**
             * Format: decimal
             * @description Years of sports training experience.
             */
            training_years?: string | null;
            /** @description Training sessions per week. */
            weekly_training_sessions?: number | null;
            /** @description Total weekly training duration in seconds. */
            weekly_training_duration_s?: number | null;
            /**
             * @description Typical self-reported training intensity for the week.
             *
             *     * `low` - Low
             *     * `moderate` - Moderate
             *     * `high` - High
             */
            weekly_training_intensity?: (components["schemas"]["WeeklyTrainingIntensityEnum"] | components["schemas"]["NullEnum"]) | null;
        };
        AuditEvent: {
            readonly id: number;
            readonly actor: number | null;
            readonly actor_reference: string;
            readonly action: components["schemas"]["AuditEventActionEnum"];
            readonly resource: string;
            readonly result: components["schemas"]["ResultEnum"];
            readonly correlation_id: string;
            /** Format: date-time */
            readonly created_at: string;
        };
        /**
         * @description * `consent.change` - Consent changed
         *     * `data.export` - Data exported
         *     * `data.deletion` - Data deleted
         *     * `ai_proposal.approval` - AI proposal approved
         * @enum {string}
         */
        AuditEventActionEnum: "consent.change" | "data.export" | "data.deletion" | "ai_proposal.approval";
        AvailabilityConflict: {
            detail: string;
            code: string;
            /** @description Stored windows that overlap the submitted one. */
            conflicts: components["schemas"]["AvailabilityWindow"][];
        };
        /** @description Base for the entries that belong to either a location or a piece of equipment. */
        AvailabilityException: {
            readonly id: number;
            readonly owner: number;
            /** @description Location that the entry applies to. Set either this or equipment_item. */
            location?: number | null;
            /** @description Piece of equipment that the entry applies to. Set either this or location. */
            equipment_item?: number | null;
            /**
             * Format: date
             * @description First day on which the resource is unavailable.
             */
            starts_on: string;
            /**
             * Format: date
             * @description Last day on which the resource is unavailable, included.
             */
            ends_on: string;
            /** @description Optional explanation, such as a loan or a holiday. */
            reason?: string;
            /** Format: date-time */
            readonly created_at: string;
            /** Format: date-time */
            readonly updated_at: string;
        };
        /** @description Base for the entries that belong to either a location or a piece of equipment. */
        AvailabilityWindow: {
            readonly id: number;
            readonly owner: number;
            /** @description Location that the entry applies to. Set either this or equipment_item. */
            location?: number | null;
            /** @description Piece of equipment that the entry applies to. Set either this or location. */
            equipment_item?: number | null;
            /** @description ISO weekdays, from 1 (Monday) to 7 (Sunday). */
            weekdays: components["schemas"]["WeekdaysEnum"][];
            /**
             * Format: time
             * @description Local time at which the window opens.
             */
            starts_at: string;
            /**
             * Format: time
             * @description Local time at which the window closes, not included. 00:00 is the end of the day. Split a window that goes past midnight in two.
             */
            ends_at: string;
            /**
             * Format: date
             * @description First date on which the window applies. Null if it has no start.
             */
            valid_from?: string | null;
            /**
             * Format: date
             * @description Last date on which the window applies. Null if it has no end.
             */
            valid_until?: string | null;
            /** Format: date-time */
            readonly created_at: string;
            /** Format: date-time */
            readonly updated_at: string;
        };
        /** @enum {unknown} */
        BlankEnum: "";
        /**
         * @description * `warm_up` - Warm-up
         *     * `main` - Main
         *     * `cool_down` - Cool-down
         * @enum {string}
         */
        BlockEnum: "warm_up" | "main" | "cool_down";
        BodyMeasurement: {
            readonly id: number;
            /**
             * Format: date
             * @description Civil date on which the weight was measured.
             */
            measured_on: string;
            /**
             * Format: decimal
             * @description Body mass in kilograms.
             */
            weight_kg: string;
            /**
             * @description How the body weight measurement was obtained.
             *
             *     * `self_reported` - SELF_REPORTED
             *     * `measured` - MEASURED
             *     * `estimated` - ESTIMATED
             *     * `imported` - IMPORTED
             *     * `calculated` - CALCULATED
             *     * `ai_inferred` - AI_INFERRED
             *     * `unknown` - UNKNOWN
             */
            provenance: components["schemas"]["ProvenanceEnum"];
            /** Format: date-time */
            readonly created_at: string;
        };
        /**
         * @description * `neck` - Neck
         *     * `shoulder` - Shoulder
         *     * `elbow` - Elbow
         *     * `wrist` - Wrist
         *     * `hand` - Hand
         *     * `fingers` - Fingers
         *     * `back` - Back
         *     * `hip` - Hip
         *     * `knee` - Knee
         *     * `ankle` - Ankle
         *     * `foot` - Foot
         * @enum {string}
         */
        BodyZoneEnum: "neck" | "shoulder" | "elbow" | "wrist" | "hand" | "fingers" | "back" | "hip" | "knee" | "ankle" | "foot";
        /**
         * @description * `fontainebleau` - Fontainebleau
         *     * `v_scale` - V scale
         * @enum {string}
         */
        BoulderGradeSystemEnum: "fontainebleau" | "v_scale";
        /**
         * @description * `high` - High
         *     * `medium` - Medium
         *     * `low` - Low
         * @enum {string}
         */
        CapabilityConfidenceEnum: "high" | "medium" | "low";
        /**
         * @description * `finger_strength` - Finger strength
         *     * `pull` - Pull
         *     * `push` - Push
         *     * `endurance` - Endurance
         *     * `power` - Power
         *     * `mobility` - Mobility
         *     * `technique` - Technique
         * @enum {string}
         */
        CapabilityDimensionEnum: "finger_strength" | "pull" | "push" | "endurance" | "power" | "mobility" | "technique";
        CapabilityMeasurement: {
            readonly id: number;
            /**
             * @description Capability dimension from the catalog.
             *
             *     * `finger_strength` - Finger strength
             *     * `pull` - Pull
             *     * `push` - Push
             *     * `endurance` - Endurance
             *     * `power` - Power
             *     * `mobility` - Mobility
             *     * `technique` - Technique
             */
            dimension: components["schemas"]["CapabilityDimensionEnum"];
            /** @description Code of the metric or scale observed, e.g. max_hang_time. */
            metric: string;
            /**
             * Format: decimal
             * @description Observed amount in the given unit. Returned in the canonical unit, as a decimal string.
             */
            value: string;
            /**
             * @description Unit of the sent value. Pounds and minutes are converted to kilograms and seconds for storage.
             *
             *     * `kg` - Kilograms
             *     * `lb` - Pounds
             *     * `s` - Seconds
             *     * `min` - Minutes
             *     * `m` - Meters
             *     * `N` - Newtons
             *     * `°` - Degrees
             *     * `reps` - Repetitions
             *     * `points` - Points
             */
            unit: components["schemas"]["CapabilityUnitEnum"];
            /**
             * @description Origin of the value: measured, self_reported, estimated, imported, calculated, ai_inferred or unknown.
             *
             *     * `self_reported` - SELF_REPORTED
             *     * `measured` - MEASURED
             *     * `estimated` - ESTIMATED
             *     * `imported` - IMPORTED
             *     * `calculated` - CALCULATED
             *     * `ai_inferred` - AI_INFERRED
             *     * `unknown` - UNKNOWN
             */
            provenance: components["schemas"]["ProvenanceEnum"];
            /**
             * Format: date
             * @description Civil date of the observation. It cannot be in the future.
             */
            date: string;
            /**
             * @description How trustworthy the value is: high, medium or low.
             *
             *     * `high` - High
             *     * `medium` - Medium
             *     * `low` - Low
             */
            confidence: components["schemas"]["CapabilityConfidenceEnum"];
            /** Format: date-time */
            readonly created_at: string;
        };
        CapabilityState: {
            dimension: components["schemas"]["CapabilityDimensionEnum"];
            /**
             * @description unknown when the athlete has no record for the dimension.
             *
             *     * `known` - Known
             *     * `unknown` - Unknown
             */
            status: components["schemas"]["CapabilityStatusEnum"];
            /** @description Record in force, or null when the status is unknown. */
            current: components["schemas"]["CapabilityMeasurement"] | null;
        };
        /**
         * @description * `known` - Known
         *     * `unknown` - Unknown
         * @enum {string}
         */
        CapabilityStatusEnum: "known" | "unknown";
        /**
         * @description * `kg` - Kilograms
         *     * `lb` - Pounds
         *     * `s` - Seconds
         *     * `min` - Minutes
         *     * `m` - Meters
         *     * `N` - Newtons
         *     * `°` - Degrees
         *     * `reps` - Repetitions
         *     * `points` - Points
         * @enum {string}
         */
        CapabilityUnitEnum: "kg" | "lb" | "s" | "min" | "m" | "N" | "°" | "reps" | "points";
        ClimbingSession: {
            readonly id: number;
            readonly owner: number;
            /**
             * Format: date
             * @description Civil date of the climbing session.
             */
            date: string;
            location: number;
            environment: components["schemas"]["EnvironmentEnum"];
            disciplines: components["schemas"]["DisciplinesEnum"][];
            /** @description Session duration in seconds. */
            duration_s: number;
            /** @description Session rating of perceived exertion, from 1 to 10. */
            rpe?: number | null;
            /** @default manual */
            source: string;
            /** @description External identifier used with source to deduplicate imports. */
            external_id?: string | null;
            /** Format: date-time */
            readonly created_at: string;
            /** Format: date-time */
            readonly updated_at: string;
        };
        /**
         * @description Reference to the occurrence that a record completes.
         *
         *     `completions.resolve_completion` turns the validated reference into a completion.
         */
        CompletedOccurrence: {
            /** @description Recurring activity it comes from. Null if it is occasional. */
            recurring_activity?: number | null;
            /** @description Occasional activity it comes from. Null if it is recurring. */
            occasional_activity?: number | null;
            /**
             * Format: date
             * @description Local date in the time zone of the scheduled activity, as listed in the schedule occurrences.
             */
            date: string;
        };
        ConsentState: {
            type: components["schemas"]["Type482Enum"];
            current_version: number;
            text: string;
            status: components["schemas"]["ConsentStateStatusEnum"];
            granted_version: number | null;
            /** Format: date-time */
            granted_at: string | null;
            /** Format: date-time */
            status_changed_at: string | null;
        };
        /**
         * @description * `not_granted` - Not granted
         *     * `granted` - Granted
         *     * `revoked` - Revoked
         *     * `outdated` - Outdated
         * @enum {string}
         */
        ConsentStateStatusEnum: "not_granted" | "granted" | "revoked" | "outdated";
        ConsentType: {
            type: components["schemas"]["Type482Enum"];
        };
        /**
         * @description * `soft` - Soft
         *     * `hard` - Hard
         * @enum {string}
         */
        ConstraintSeverityEnum: "soft" | "hard";
        Credentials: {
            username: string;
            password: string;
        };
        CsrfToken: {
            csrf_token: string;
        };
        /**
         * @description * `boulder` - Boulder
         *     * `sport` - Sport
         *     * `trad` - Traditional
         *     * `speed` - Speed
         * @enum {string}
         */
        DisciplinesEnum: "boulder" | "sport" | "trad" | "speed";
        /**
         * @description * `indoor` - Indoor
         *     * `outdoor` - Outdoor
         * @enum {string}
         */
        EnvironmentEnum: "indoor" | "outdoor";
        EquipmentItem: {
            readonly id: number;
            readonly owner: number;
            location: number;
            equipment_type: number;
            /** @description Optional label to tell similar pieces apart. */
            name?: string;
            /** @description Properties that the equipment type admits. Quantities are returned as numbers in the canonical unit declared by properties_schema. They are accepted in that form or as {"value": 10, "unit": "mm"}. */
            properties?: {
                [key: string]: unknown;
            };
            /** @description Version of the type's properties schema that the properties were validated against. */
            readonly schema_version: number;
            /** @description JSON Schema of that version, with the canonical unit of each numeric property. */
            readonly properties_schema: unknown;
            /** Format: date-time */
            readonly created_at: string;
            /** Format: date-time */
            readonly updated_at: string;
        };
        EquipmentType: {
            readonly id: number;
            readonly owner: number | null;
            readonly slug: string;
            name: string;
            description?: string;
            /** @description Version of the properties schema that new equipment of this type validates against. */
            readonly schema_version: number | null;
            /** @description JSON Schema of the properties that the type admits. Numeric properties carry their canonical unit in x-unit. Custom types accept string, number, integer, boolean and array properties without references or patterns, and default to no properties. Changing it publishes a new version. */
            properties_schema?: unknown;
            /** Format: date-time */
            readonly created_at: string;
            /** Format: date-time */
            readonly updated_at: string;
        };
        ErrorDetail: {
            detail: string;
        };
        Exercise: {
            readonly id: number;
            readonly name: string;
            readonly description: string;
            readonly cues: string[];
            readonly objectives: string[];
            readonly primary_capacities: components["schemas"]["ExerciseCapacityEnum"][];
            readonly secondary_capacities: components["schemas"]["ExerciseCapacityEnum"][];
            readonly movement_patterns: components["schemas"]["RestrictedMovementPatternsEnum"][];
            readonly minimum_experience: components["schemas"]["MinimumExperienceEnum"];
            readonly intensity: components["schemas"]["IntensityEnum"];
            readonly intensity_notes: string;
            readonly parameters: components["schemas"]["ExerciseParameter"][];
            readonly precautions: components["schemas"]["ExercisePrecaution"][];
            readonly is_excluded: boolean;
        };
        /**
         * @description * `strength` - Strength
         *     * `finger_strength` - Finger strength
         *     * `power` - Power
         *     * `endurance` - Endurance
         *     * `power_endurance` - Power endurance
         *     * `mobility` - Mobility
         *     * `stability` - Stability
         *     * `technique` - Technique
         * @enum {string}
         */
        ExerciseCapacityEnum: "strength" | "finger_strength" | "power" | "endurance" | "power_endurance" | "mobility" | "stability" | "technique";
        ExerciseParameter: {
            code: components["schemas"]["ExerciseParameterCodeEnum"];
            /**
             * @description How a value is written: an integer, a decimal number, a choice or text.
             *
             *     * `integer` - Integer
             *     * `decimal` - Decimal
             *     * `choice` - Choice
             *     * `text` - Text
             */
            type: components["schemas"]["ExerciseParameterTypeEnum"];
            /**
             * @description Canonical unit of the values, or null for counts, scales and labels.
             *
             *     * `kg` - kg
             *     * `mm` - mm
             *     * `reps` - reps
             *     * `s` - s
             */
            unit: (components["schemas"]["ExerciseParameterUnitEnum"] | components["schemas"]["NullEnum"]) | null;
            /**
             * Format: decimal
             * @description Lowest accepted value, or null when the parameter has no numeric range.
             */
            min: string | null;
            /**
             * Format: decimal
             * @description Highest accepted value, or null when the parameter has no numeric range.
             */
            max: string | null;
            /** @description Accepted labels of a choice parameter; empty otherwise. */
            choices: string[];
            /** @description Regular expression a text value must match, or null. */
            pattern: string | null;
            /** @description True when a prescription or a logged result of the exercise is incomplete without this parameter. */
            readonly required: boolean;
        };
        /**
         * @description * `sets` - Sets
         *     * `reps` - Repetitions
         *     * `load` - Load
         *     * `assistance` - Assistance
         *     * `duration` - Duration
         *     * `rest` - Rest
         *     * `rpe` - RPE
         *     * `rir` - RIR
         *     * `tempo` - Tempo
         *     * `grip` - Grip
         *     * `edge` - Edge
         * @enum {string}
         */
        ExerciseParameterCodeEnum: "sets" | "reps" | "load" | "assistance" | "duration" | "rest" | "rpe" | "rir" | "tempo" | "grip" | "edge";
        /**
         * @description * `integer` - Integer
         *     * `decimal` - Decimal
         *     * `choice` - Choice
         *     * `text` - Text
         * @enum {string}
         */
        ExerciseParameterTypeEnum: "integer" | "decimal" | "choice" | "text";
        /**
         * @description * `kg` - kg
         *     * `mm` - mm
         *     * `reps` - reps
         *     * `s` - s
         * @enum {string}
         */
        ExerciseParameterUnitEnum: "kg" | "mm" | "reps" | "s";
        ExercisePrecaution: {
            readonly body_zone: components["schemas"]["BodyZoneEnum"];
            readonly note: string;
        };
        ExercisePreference: {
            readonly id: number;
            exercise_id?: number | null;
            movement_pattern?: (components["schemas"]["RestrictedMovementPatternsEnum"] | components["schemas"]["BlankEnum"] | components["schemas"]["NullEnum"]) | null;
            preference_type: components["schemas"]["PreferenceTypeEnum"];
            readonly constraint_type: components["schemas"]["ConstraintSeverityEnum"];
            /** Format: date-time */
            readonly created_at: string;
            /** Format: date-time */
            readonly updated_at: string;
        };
        /**
         * @description * `fixed` - Fixed
         *     * `flexible` - Flexible
         * @enum {string}
         */
        FlexibilityEnum: "fixed" | "flexible";
        FreeSlot: {
            /** Format: date-time */
            starts_at: string;
            /**
             * Format: date-time
             * @description Exclusive.
             */
            ends_at: string;
        };
        FreeTime: {
            /** Format: date */
            date: string;
            /** @description Time without activities that the hard constraints allow, in the athlete's time zone. Empty on rest days or without training time left. */
            slots: components["schemas"]["FreeSlot"][];
            /** @description Training time left under the hard daily and weekly maximums, in seconds. The slots can add up to more. Null means no maximum. */
            remaining_training_s: number | null;
        };
        GeneralActivity: {
            readonly id: number;
            readonly owner: number;
            type: components["schemas"]["GeneralActivityTypeEnum"];
            /**
             * Format: date
             * @description Civil date of the activity. It cannot be in the future.
             */
            date: string;
            /** @description Duration in seconds. */
            duration_s: number;
            /**
             * Format: decimal
             * @description Distance in meters, if it applies.
             */
            distance_m?: string | null;
            /** @description Intensity as rating of perceived exertion, from 1 to 10. Null means unknown. */
            rpe?: number | null;
            /**
             * @description Where the data comes from. self_reported: entered manually. measured: recorded by a device.
             *
             *     * `self_reported` - Entered manually
             *     * `measured` - Measured by a device
             *     * `imported` - Imported
             *     * `calculated` - Calculated
             *     * `estimated` - Estimated
             */
            provenance?: components["schemas"]["GeneralActivityProvenanceEnum"];
            /**
             * @description Provider or device that identifies the activity.
             * @default manual
             */
            source: string;
            /** @description Identifier in the source, used with it to reject duplicates. */
            external_id?: string | null;
            /** @description Schedule occurrence that this activity completes. Null unlinks it. */
            occurrence?: components["schemas"]["CompletedOccurrence"] | null;
            /** Format: date-time */
            readonly created_at: string;
            /** Format: date-time */
            readonly updated_at: string;
        };
        /**
         * @description * `self_reported` - Entered manually
         *     * `measured` - Measured by a device
         *     * `imported` - Imported
         *     * `calculated` - Calculated
         *     * `estimated` - Estimated
         * @enum {string}
         */
        GeneralActivityProvenanceEnum: "self_reported" | "measured" | "imported" | "calculated" | "estimated";
        /**
         * @description * `running` - Running
         *     * `cycling` - Cycling
         *     * `swimming` - Swimming
         *     * `walking` - Walking
         *     * `hiking` - Hiking
         *     * `rowing` - Rowing
         *     * `yoga` - Yoga
         *     * `team_sport` - Team sport
         *     * `other_sport` - Other sport
         * @enum {string}
         */
        GeneralActivityTypeEnum: "running" | "cycling" | "swimming" | "walking" | "hiking" | "rowing" | "yoga" | "team_sport" | "other_sport";
        GrantConsent: {
            type: components["schemas"]["Type482Enum"];
            version: number;
        };
        HealthResponse: {
            status: components["schemas"]["HealthStatus"];
            database: components["schemas"]["HealthStatus"];
            redis: components["schemas"]["HealthStatus"];
        };
        /**
         * @description * `ok` - ok
         *     * `unavailable` - unavailable
         * @enum {string}
         */
        HealthStatus: "ok" | "unavailable";
        Injury: {
            readonly id: number;
            description: string;
            body_zone: components["schemas"]["BodyZoneEnum"];
            severity: components["schemas"]["InjurySeverityEnum"];
            status?: components["schemas"]["InjuryStatusEnum"];
            restricted_movement_patterns?: components["schemas"]["RestrictedMovementPatternsEnum"][];
            /** Format: date-time */
            readonly created_at: string;
            /** Format: date-time */
            readonly updated_at: string;
            /** Format: date-time */
            readonly status_changed_at: string;
            /** Format: date-time */
            readonly resolved_at: string | null;
        };
        /**
         * @description * `mild` - Mild
         *     * `moderate` - Moderate
         *     * `severe` - Severe
         * @enum {string}
         */
        InjurySeverityEnum: "mild" | "moderate" | "severe";
        /**
         * @description * `active` - Active
         *     * `recovering` - Recovering
         *     * `resolved` - Resolved
         * @enum {string}
         */
        InjuryStatusEnum: "active" | "recovering" | "resolved";
        /**
         * @description * `low` - Low
         *     * `moderate` - Moderate
         *     * `high` - High
         *     * `maximal` - Maximal
         * @enum {string}
         */
        IntensityEnum: "low" | "moderate" | "high" | "maximal";
        /**
         * @description * `es` - Español
         *     * `en` - Inglés
         * @enum {string}
         */
        LanguageEnum: "es" | "en";
        Location: {
            readonly id: number;
            readonly owner: number;
            name: string;
            type: components["schemas"]["LocationTypeEnum"];
            readonly is_archived: boolean;
            /** Format: date-time */
            readonly created_at: string;
            /** Format: date-time */
            readonly updated_at: string;
        };
        /**
         * @description * `home` - Home
         *     * `climbing_gym` - Climbing gym
         *     * `gym` - Gym
         *     * `outdoor` - Outdoor
         *     * `other` - Other
         * @enum {string}
         */
        LocationTypeEnum: "home" | "climbing_gym" | "gym" | "outdoor" | "other";
        LoginResponse: {
            csrf_token: string;
            user: components["schemas"]["SessionUser"];
        };
        MaxDurationParameters: {
            /** @description Maximum training time per local day, in seconds. */
            max_daily_s?: number;
            /** @description Maximum training time per week from Monday to Sunday, in seconds. */
            max_weekly_s?: number;
        };
        /**
         * @description * `beginner` - Beginner
         *     * `intermediate` - Intermediate
         *     * `advanced` - Advanced
         * @enum {string}
         */
        MinimumExperienceEnum: "beginner" | "intermediate" | "advanced";
        /** @enum {unknown} */
        NullEnum: null;
        OccasionalActivity: {
            readonly id: number;
            readonly owner: number;
            type: components["schemas"]["ActivityTypeEnum"];
            /**
             * Format: date
             * @description The only local date on which it happens.
             */
            date: string;
            /**
             * Format: time
             * @description Local start time in time_zone, as HH:MM or HH:MM:SS without offset.
             */
            start_time: string;
            /** @description IANA time zone of the activity. Defaults to the athlete's time zone. */
            time_zone?: string;
            /** @description Duration in seconds, up to 24 hours. */
            duration_s: number;
            location?: number | null;
            flexibility: components["schemas"]["FlexibilityEnum"];
            /** @description Locked activities cannot be removed, replaced or rescheduled by the planner. */
            is_locked?: boolean;
            /** @description Whether the planner may remove the activity. False when locked. */
            readonly is_removable: boolean;
            /** @description Whether the planner may replace the activity. False when locked. */
            readonly is_replaceable: boolean;
            /** @description Whether the planner may propose another time. False when locked or fixed. */
            readonly is_reschedulable: boolean;
            /** Format: date-time */
            readonly created_at: string;
            /** Format: date-time */
            readonly updated_at: string;
        };
        Occurrence: {
            occurrence: components["schemas"]["OccurrenceReference"];
            type: components["schemas"]["ActivityTypeEnum"];
            /**
             * Format: date-time
             * @description Start in the athlete's time zone, with its UTC offset.
             */
            starts_at: string;
            /**
             * Format: date-time
             * @description End in the athlete's time zone, exclusive.
             */
            ends_at: string;
            duration_s: number;
            readonly location: string | null;
            flexibility: components["schemas"]["FlexibilityEnum"];
            is_locked: boolean;
            is_removable: boolean;
            is_replaceable: boolean;
            is_reschedulable: boolean;
            /** @description Whether the athlete recorded it as done. */
            is_completed: boolean;
            /**
             * @description Set when a clock change makes the local start time doubtful. ambiguous: it happens twice and the first one is used. nonexistent: it is skipped, so it moves forward as much as the clock. Otherwise null.
             *
             *     * `ambiguous` - ambiguous
             *     * `nonexistent` - nonexistent
             */
            start_time_issue: (components["schemas"]["StartTimeIssueEnum"] | components["schemas"]["NullEnum"]) | null;
            /** @description Occurrences at the same time, even if they are outside the range. Consecutive ones do not overlap. */
            overlaps: components["schemas"]["OccurrenceReference"][];
        };
        /** @description Identifies an occurrence. It has no id because it is not stored. */
        OccurrenceReference: {
            /** @description Recurring activity it comes from. Null if it is occasional. */
            readonly recurring_activity: number | null;
            /** @description Occasional activity it comes from. Null if it is recurring. */
            readonly occasional_activity: number | null;
            /**
             * Format: date
             * @description Local date in the time zone of the activity, as used by temporary modifications. It can differ from the date of starts_at.
             */
            date: string;
        };
        PatchedAthleteGoalUpdate: {
            readonly id?: number;
            /** @description Category chosen by the athlete. */
            type?: string;
            description?: string;
            /** @description Optional observable success metric represented as JSON. */
            target_metric?: unknown;
            priority?: components["schemas"]["PriorityEnum"];
            /**
             * Format: date
             * @description Optional target date in YYYY-MM-DD format.
             */
            target_date?: string | null;
            status?: components["schemas"]["StatusD7aEnum"];
            /** Format: date-time */
            readonly status_changed_at?: string;
            /** Format: date-time */
            readonly created_at?: string;
            /** Format: date-time */
            readonly updated_at?: string;
        };
        PatchedAthletePreferences: {
            language?: components["schemas"]["LanguageEnum"];
            time_zone?: string;
            unit_system?: components["schemas"]["UnitSystemEnum"];
            boulder_grade_system?: components["schemas"]["BoulderGradeSystemEnum"];
            sport_grade_system?: components["schemas"]["SportGradeSystemEnum"];
        };
        PatchedAthleteProfile: {
            display_name?: string | null;
            /** Format: date */
            birth_date?: string | null;
            /**
             * Format: decimal
             * @description Height in meters.
             */
            height_m?: string | null;
            /**
             * Format: decimal
             * @description Body mass in kilograms.
             */
            weight_kg?: string | null;
            /**
             * Format: decimal
             * @description Years of sports training experience.
             */
            training_years?: string | null;
            /** @description Training sessions per week. */
            weekly_training_sessions?: number | null;
            /** @description Total weekly training duration in seconds. */
            weekly_training_duration_s?: number | null;
            /**
             * @description Typical self-reported training intensity for the week.
             *
             *     * `low` - Low
             *     * `moderate` - Moderate
             *     * `high` - High
             */
            weekly_training_intensity?: (components["schemas"]["WeeklyTrainingIntensityEnum"] | components["schemas"]["NullEnum"]) | null;
        };
        /** @description Base for the entries that belong to either a location or a piece of equipment. */
        PatchedAvailabilityException: {
            readonly id?: number;
            readonly owner?: number;
            /** @description Location that the entry applies to. Set either this or equipment_item. */
            location?: number | null;
            /** @description Piece of equipment that the entry applies to. Set either this or location. */
            equipment_item?: number | null;
            /**
             * Format: date
             * @description First day on which the resource is unavailable.
             */
            starts_on?: string;
            /**
             * Format: date
             * @description Last day on which the resource is unavailable, included.
             */
            ends_on?: string;
            /** @description Optional explanation, such as a loan or a holiday. */
            reason?: string;
            /** Format: date-time */
            readonly created_at?: string;
            /** Format: date-time */
            readonly updated_at?: string;
        };
        /** @description Base for the entries that belong to either a location or a piece of equipment. */
        PatchedAvailabilityWindow: {
            readonly id?: number;
            readonly owner?: number;
            /** @description Location that the entry applies to. Set either this or equipment_item. */
            location?: number | null;
            /** @description Piece of equipment that the entry applies to. Set either this or location. */
            equipment_item?: number | null;
            /** @description ISO weekdays, from 1 (Monday) to 7 (Sunday). */
            weekdays?: components["schemas"]["WeekdaysEnum"][];
            /**
             * Format: time
             * @description Local time at which the window opens.
             */
            starts_at?: string;
            /**
             * Format: time
             * @description Local time at which the window closes, not included. 00:00 is the end of the day. Split a window that goes past midnight in two.
             */
            ends_at?: string;
            /**
             * Format: date
             * @description First date on which the window applies. Null if it has no start.
             */
            valid_from?: string | null;
            /**
             * Format: date
             * @description Last date on which the window applies. Null if it has no end.
             */
            valid_until?: string | null;
            /** Format: date-time */
            readonly created_at?: string;
            /** Format: date-time */
            readonly updated_at?: string;
        };
        PatchedClimbingSession: {
            readonly id?: number;
            readonly owner?: number;
            /**
             * Format: date
             * @description Civil date of the climbing session.
             */
            date?: string;
            location?: number;
            environment?: components["schemas"]["EnvironmentEnum"];
            disciplines?: components["schemas"]["DisciplinesEnum"][];
            /** @description Session duration in seconds. */
            duration_s?: number;
            /** @description Session rating of perceived exertion, from 1 to 10. */
            rpe?: number | null;
            /** @default manual */
            source: string;
            /** @description External identifier used with source to deduplicate imports. */
            external_id?: string | null;
            /** Format: date-time */
            readonly created_at?: string;
            /** Format: date-time */
            readonly updated_at?: string;
        };
        PatchedEquipmentItem: {
            readonly id?: number;
            readonly owner?: number;
            location?: number;
            equipment_type?: number;
            /** @description Optional label to tell similar pieces apart. */
            name?: string;
            /** @description Properties that the equipment type admits. Quantities are returned as numbers in the canonical unit declared by properties_schema. They are accepted in that form or as {"value": 10, "unit": "mm"}. */
            properties?: {
                [key: string]: unknown;
            };
            /** @description Version of the type's properties schema that the properties were validated against. */
            readonly schema_version?: number;
            /** @description JSON Schema of that version, with the canonical unit of each numeric property. */
            readonly properties_schema?: unknown;
            /** Format: date-time */
            readonly created_at?: string;
            /** Format: date-time */
            readonly updated_at?: string;
        };
        PatchedEquipmentType: {
            readonly id?: number;
            readonly owner?: number | null;
            readonly slug?: string;
            name?: string;
            description?: string;
            /** @description Version of the properties schema that new equipment of this type validates against. */
            readonly schema_version?: number | null;
            /** @description JSON Schema of the properties that the type admits. Numeric properties carry their canonical unit in x-unit. Custom types accept string, number, integer, boolean and array properties without references or patterns, and default to no properties. Changing it publishes a new version. */
            properties_schema?: unknown;
            /** Format: date-time */
            readonly created_at?: string;
            /** Format: date-time */
            readonly updated_at?: string;
        };
        PatchedExercisePreference: {
            readonly id?: number;
            exercise_id?: number | null;
            movement_pattern?: (components["schemas"]["RestrictedMovementPatternsEnum"] | components["schemas"]["BlankEnum"] | components["schemas"]["NullEnum"]) | null;
            preference_type?: components["schemas"]["PreferenceTypeEnum"];
            readonly constraint_type?: components["schemas"]["ConstraintSeverityEnum"];
            /** Format: date-time */
            readonly created_at?: string;
            /** Format: date-time */
            readonly updated_at?: string;
        };
        PatchedGeneralActivity: {
            readonly id?: number;
            readonly owner?: number;
            type?: components["schemas"]["GeneralActivityTypeEnum"];
            /**
             * Format: date
             * @description Civil date of the activity. It cannot be in the future.
             */
            date?: string;
            /** @description Duration in seconds. */
            duration_s?: number;
            /**
             * Format: decimal
             * @description Distance in meters, if it applies.
             */
            distance_m?: string | null;
            /** @description Intensity as rating of perceived exertion, from 1 to 10. Null means unknown. */
            rpe?: number | null;
            /**
             * @description Where the data comes from. self_reported: entered manually. measured: recorded by a device.
             *
             *     * `self_reported` - Entered manually
             *     * `measured` - Measured by a device
             *     * `imported` - Imported
             *     * `calculated` - Calculated
             *     * `estimated` - Estimated
             */
            provenance?: components["schemas"]["GeneralActivityProvenanceEnum"];
            /**
             * @description Provider or device that identifies the activity.
             * @default manual
             */
            source: string;
            /** @description Identifier in the source, used with it to reject duplicates. */
            external_id?: string | null;
            /** @description Schedule occurrence that this activity completes. Null unlinks it. */
            occurrence?: components["schemas"]["CompletedOccurrence"] | null;
            /** Format: date-time */
            readonly created_at?: string;
            /** Format: date-time */
            readonly updated_at?: string;
        };
        PatchedInjury: {
            readonly id?: number;
            description?: string;
            body_zone?: components["schemas"]["BodyZoneEnum"];
            severity?: components["schemas"]["InjurySeverityEnum"];
            status?: components["schemas"]["InjuryStatusEnum"];
            restricted_movement_patterns?: components["schemas"]["RestrictedMovementPatternsEnum"][];
            /** Format: date-time */
            readonly created_at?: string;
            /** Format: date-time */
            readonly updated_at?: string;
            /** Format: date-time */
            readonly status_changed_at?: string;
            /** Format: date-time */
            readonly resolved_at?: string | null;
        };
        PatchedLocation: {
            readonly id?: number;
            readonly owner?: number;
            name?: string;
            type?: components["schemas"]["LocationTypeEnum"];
            readonly is_archived?: boolean;
            /** Format: date-time */
            readonly created_at?: string;
            /** Format: date-time */
            readonly updated_at?: string;
        };
        PatchedOccasionalActivity: {
            readonly id?: number;
            readonly owner?: number;
            type?: components["schemas"]["ActivityTypeEnum"];
            /**
             * Format: date
             * @description The only local date on which it happens.
             */
            date?: string;
            /**
             * Format: time
             * @description Local start time in time_zone, as HH:MM or HH:MM:SS without offset.
             */
            start_time?: string;
            /** @description IANA time zone of the activity. Defaults to the athlete's time zone. */
            time_zone?: string;
            /** @description Duration in seconds, up to 24 hours. */
            duration_s?: number;
            location?: number | null;
            flexibility?: components["schemas"]["FlexibilityEnum"];
            /** @description Locked activities cannot be removed, replaced or rescheduled by the planner. */
            is_locked?: boolean;
            /** @description Whether the planner may remove the activity. False when locked. */
            readonly is_removable?: boolean;
            /** @description Whether the planner may replace the activity. False when locked. */
            readonly is_replaceable?: boolean;
            /** @description Whether the planner may propose another time. False when locked or fixed. */
            readonly is_reschedulable?: boolean;
            /** Format: date-time */
            readonly created_at?: string;
            /** Format: date-time */
            readonly updated_at?: string;
        };
        /** @description Needs the plan, locked when writing, in the context. */
        PatchedPlanPhase: {
            readonly id?: number;
            readonly plan?: number;
            /** @description Phase that contains it: a macrocycle for mesocycles and a mesocycle for microcycles. Null for macrocycles. */
            parent?: number | null;
            /**
             * @description It cannot change after the phase is created.
             *
             *     * `macrocycle` - Macrocycle
             *     * `mesocycle` - Mesocycle
             *     * `microcycle` - Microcycle
             */
            type?: components["schemas"]["PlanPhaseTypeEnum"];
            name?: string;
            description?: string;
            /**
             * Format: date
             * @description First civil date, within the phase or plan that contains it.
             */
            starts_on?: string;
            /**
             * Format: date
             * @description Last civil date, inclusive. Phases with the same parent cannot share dates.
             */
            ends_on?: string;
            /** Format: date-time */
            readonly created_at?: string;
            /** Format: date-time */
            readonly updated_at?: string;
        };
        /** @description Needs the plan, locked when writing, in the context. */
        PatchedPlannedSession: {
            readonly id?: number;
            readonly plan?: number;
            /**
             * Format: date
             * @description Civil date, within the dates of the plan.
             */
            date?: string;
            location?: number;
            name?: string;
            notes?: string;
            /** @description Estimated duration in seconds. */
            estimated_duration_s?: number;
            /** @description Exercises in the order to perform them. */
            readonly prescriptions?: components["schemas"]["PrescribedExercise"][];
            /** Format: date-time */
            readonly created_at?: string;
            /** Format: date-time */
            readonly updated_at?: string;
        };
        PatchedPrescribedExercise: {
            readonly id?: number;
            readonly session?: number;
            exercise?: number;
            /**
             * @description Part of the session. Changing it moves the exercise to the end of the new block.
             *
             *     * `warm_up` - Warm-up
             *     * `main` - Main
             *     * `cool_down` - Cool-down
             * @default main
             */
            block: components["schemas"]["BlockEnum"];
            /** @description Place within the block, from 1. New exercises go last. */
            readonly position?: number;
            /** @description Values of the parameters that the exercise supports, replaced as a whole. Quantities are returned in their canonical unit, and a bare number is read in that unit. The load is absolute (kg, g or lb) or relative to the athlete's maximum in the exercise (%). */
            parameters?: {
                sets?: number;
                reps?: {
                    value: number;
                    unit: string;
                };
                load?: {
                    value: number;
                    unit: string;
                };
                assistance?: {
                    value: number;
                    unit: string;
                };
                duration?: {
                    value: number;
                    unit: string;
                };
                rest?: {
                    value: number;
                    unit: string;
                };
                rpe?: number;
                rir?: number;
                tempo?: string;
                grip?: string;
                edge?: {
                    value: number;
                    unit: string;
                };
            };
            notes?: string;
            /** Format: date-time */
            readonly created_at?: string;
            /** Format: date-time */
            readonly updated_at?: string;
        };
        PatchedRecurringActivity: {
            readonly id?: number;
            readonly owner?: number;
            type?: components["schemas"]["ActivityTypeEnum"];
            /** @description ISO weekdays on which it repeats every week, from 1 (Monday) to 7 (Sunday). */
            weekdays?: components["schemas"]["WeekdaysEnum"][];
            /**
             * Format: date
             * @description First local date the rule applies to. Defaults to today.
             */
            starts_on?: string;
            /**
             * Format: date
             * @description Last local date the rule applies to, inclusive. Null means no end.
             */
            ends_on?: string | null;
            /**
             * Format: time
             * @description Local start time in time_zone, as HH:MM or HH:MM:SS without offset.
             */
            start_time?: string;
            /** @description IANA time zone of the activity. Defaults to the athlete's time zone. */
            time_zone?: string;
            /** @description Duration in seconds, up to 24 hours. */
            duration_s?: number;
            location?: number | null;
            flexibility?: components["schemas"]["FlexibilityEnum"];
            /** @description Locked activities cannot be removed, replaced or rescheduled by the planner. */
            is_locked?: boolean;
            /** @description Whether the planner may remove the activity. False when locked. */
            readonly is_removable?: boolean;
            /** @description Whether the planner may replace the activity. False when locked. */
            readonly is_replaceable?: boolean;
            /** @description Whether the planner may propose another time. False when locked or fixed. */
            readonly is_reschedulable?: boolean;
            /** Format: date-time */
            readonly created_at?: string;
            /** Format: date-time */
            readonly updated_at?: string;
        };
        PatchedScheduleConstraint: {
            readonly id?: number;
            readonly owner?: number;
            /**
             * @description rest_days: days without training. max_duration: maximum training time, once per severity. time_window: when to train.
             *
             *     * `rest_days` - Rest days
             *     * `max_duration` - Maximum duration
             *     * `time_window` - Time window
             */
            type?: components["schemas"]["ScheduleConstraintTypeEnum"];
            /**
             * @description hard: the planner must comply. soft: a preference that can yield.
             *
             *     * `hard` - Hard
             *     * `soft` - Soft
             */
            severity?: components["schemas"]["ConstraintSeverityEnum"];
            /** @description Parameters of the constraint type. An update replaces all of them. */
            parameters?: components["schemas"]["ScheduleConstraintParameters"];
            /** Format: date-time */
            readonly created_at?: string;
            /** Format: date-time */
            readonly updated_at?: string;
        };
        PatchedTemporaryModification: {
            readonly id?: number;
            readonly owner?: number;
            /** @description Activity it alters. Null cancels every recurring activity in the range; occasional activities are kept. */
            recurring_activity?: number | null;
            /**
             * @description Cancel the occurrences or change some of their values. If several modifications reach the same occurrence, a cancellation wins; otherwise the newest value of each field applies.
             *
             *     * `cancel` - Cancel
             *     * `change` - Change
             */
            action?: components["schemas"]["TemporaryModificationActionEnum"];
            /**
             * Format: date
             * @description First local date affected.
             */
            starts_on?: string;
            /**
             * Format: date
             * @description Last local date affected, inclusive. Equal to starts_on for a single date.
             */
            ends_on?: string;
            /**
             * Format: time
             * @description Temporary start time in the time zone of the activity, without offset. Null keeps the usual one.
             */
            start_time?: string | null;
            /** @description Temporary duration in seconds. Null keeps the usual one. */
            duration_s?: number | null;
            /** @description Temporary location. Null keeps the usual one. */
            location?: number | null;
            /** Format: date-time */
            readonly created_at?: string;
            /** Format: date-time */
            readonly updated_at?: string;
        };
        PatchedTrainingPlan: {
            readonly id?: number;
            readonly owner?: number;
            name?: string;
            description?: string;
            /**
             * Format: date
             * @description First civil date of the plan.
             */
            starts_on?: string;
            /**
             * Format: date
             * @description Last civil date of the plan, inclusive.
             */
            ends_on?: string;
            /**
             * @description Plans start as draft. Activating one archives the active one.
             *
             *     * `draft` - Draft
             *     * `active` - Active
             *     * `archived` - Archived
             */
            readonly status?: components["schemas"]["TrainingPlanStatusEnum"];
            /**
             * @description How the plan was created: by hand, from a template or by AI.
             *
             *     * `manual` - Manual
             *     * `template` - Template
             *     * `ai` - AI
             */
            readonly origin?: components["schemas"]["TrainingPlanOriginEnum"];
            /** Format: date-time */
            readonly created_at?: string;
            /** Format: date-time */
            readonly updated_at?: string;
        };
        PatchedTrainingSession: {
            readonly id?: number;
            readonly owner?: number;
            /**
             * Format: int64
             * @description Planned session this one carries out, or null when it was ad hoc.
             */
            planned_session?: number | null;
            /**
             * Format: date
             * @description Civil date of the session. It cannot be in the future.
             */
            date?: string;
            /** @description Session duration in seconds. */
            duration_s?: number | null;
            /** @description Session rating of perceived exertion, from 1 to 10. */
            rpe?: number | null;
            /** @description Pain or discomfort noticed during the session. */
            pain_notes?: string;
            /**
             * @description Origin of the values reported in the session and its sets.
             *
             *     * `self_reported` - SELF_REPORTED
             *     * `measured` - MEASURED
             *     * `estimated` - ESTIMATED
             *     * `imported` - IMPORTED
             *     * `calculated` - CALCULATED
             *     * `ai_inferred` - AI_INFERRED
             *     * `unknown` - UNKNOWN
             */
            readonly provenance?: components["schemas"]["ProvenanceEnum"];
            /** @description Sets in the order they were performed. Sending them replaces all the sets of the session. */
            sets?: components["schemas"]["PerformedSet"][];
            /** Format: date-time */
            readonly created_at?: string;
            /** Format: date-time */
            readonly updated_at?: string;
        };
        PerformedSet: {
            readonly id: number;
            /** @description Order within the session, starting at 1. */
            readonly position: number;
            /**
             * Format: int64
             * @description Identifier of an exercise of the catalog.
             */
            exercise: number;
            /**
             * @description Results by parameter code of the exercise, except `sets`: each entry is one set. A quantity may be sent as {value, unit}. Returned in canonical units, with decimals as strings.
             * @example {
             *       "reps": 5,
             *       "load": {
             *         "value": 45,
             *         "unit": "lb"
             *       },
             *       "rpe": 8.5
             *     }
             */
            metrics: {
                [key: string]: number | string | {
                    value: number | string;
                    unit: string;
                };
            };
        };
        PersonalExport: {
            /** Format: uuid */
            id: string;
            status: components["schemas"]["PersonalExportStatusEnum"];
            /** @description Relative download URL when ready. Valid for up to 10 minutes. */
            download_url: string | null;
        };
        /**
         * @description * `pending` - Pending
         *     * `ready` - Ready
         *     * `failed` - Failed
         * @enum {string}
         */
        PersonalExportStatusEnum: "pending" | "ready" | "failed";
        /** @description Needs the plan, locked when writing, in the context. */
        PlanPhase: {
            readonly id: number;
            readonly plan: number;
            /** @description Phase that contains it: a macrocycle for mesocycles and a mesocycle for microcycles. Null for macrocycles. */
            parent?: number | null;
            /**
             * @description It cannot change after the phase is created.
             *
             *     * `macrocycle` - Macrocycle
             *     * `mesocycle` - Mesocycle
             *     * `microcycle` - Microcycle
             */
            type: components["schemas"]["PlanPhaseTypeEnum"];
            name: string;
            description?: string;
            /**
             * Format: date
             * @description First civil date, within the phase or plan that contains it.
             */
            starts_on: string;
            /**
             * Format: date
             * @description Last civil date, inclusive. Phases with the same parent cannot share dates.
             */
            ends_on: string;
            /** Format: date-time */
            readonly created_at: string;
            /** Format: date-time */
            readonly updated_at: string;
        };
        /**
         * @description * `macrocycle` - Macrocycle
         *     * `mesocycle` - Mesocycle
         *     * `microcycle` - Microcycle
         * @enum {string}
         */
        PlanPhaseTypeEnum: "macrocycle" | "mesocycle" | "microcycle";
        /** @description Needs the plan, locked when writing, in the context. */
        PlannedSession: {
            readonly id: number;
            readonly plan: number;
            /**
             * Format: date
             * @description Civil date, within the dates of the plan.
             */
            date: string;
            location: number;
            name: string;
            notes?: string;
            /** @description Estimated duration in seconds. */
            estimated_duration_s: number;
            /** @description Exercises in the order to perform them. */
            readonly prescriptions: components["schemas"]["PrescribedExercise"][];
            /** Format: date-time */
            readonly created_at: string;
            /** Format: date-time */
            readonly updated_at: string;
        };
        /**
         * @description * `preferred` - Preferred
         *     * `excluded` - Excluded
         * @enum {string}
         */
        PreferenceTypeEnum: "preferred" | "excluded";
        PrescribedExercise: {
            readonly id: number;
            readonly session: number;
            exercise: number;
            /**
             * @description Part of the session. Changing it moves the exercise to the end of the new block.
             *
             *     * `warm_up` - Warm-up
             *     * `main` - Main
             *     * `cool_down` - Cool-down
             * @default main
             */
            block: components["schemas"]["BlockEnum"];
            /** @description Place within the block, from 1. New exercises go last. */
            readonly position: number;
            /** @description Values of the parameters that the exercise supports, replaced as a whole. Quantities are returned in their canonical unit, and a bare number is read in that unit. The load is absolute (kg, g or lb) or relative to the athlete's maximum in the exercise (%). */
            parameters: {
                sets?: number;
                reps?: {
                    value: number;
                    unit: string;
                };
                load?: {
                    value: number;
                    unit: string;
                };
                assistance?: {
                    value: number;
                    unit: string;
                };
                duration?: {
                    value: number;
                    unit: string;
                };
                rest?: {
                    value: number;
                    unit: string;
                };
                rpe?: number;
                rir?: number;
                tempo?: string;
                grip?: string;
                edge?: {
                    value: number;
                    unit: string;
                };
            };
            notes?: string;
            /** Format: date-time */
            readonly created_at: string;
            /** Format: date-time */
            readonly updated_at: string;
        };
        /** @description The whole arrangement of a session. Needs the session in the context. */
        PrescriptionOrder: {
            /** @description Prescription ids of the warm-up, in order. */
            warm_up: number[];
            /** @description Prescription ids of the main block, in order. */
            main: number[];
            /** @description Prescription ids of the cool-down, in order. */
            cool_down: number[];
        };
        /**
         * @description * `primary` - Primary
         *     * `secondary` - Secondary
         * @enum {string}
         */
        PriorityEnum: "primary" | "secondary";
        /**
         * @description * `self_reported` - SELF_REPORTED
         *     * `measured` - MEASURED
         *     * `estimated` - ESTIMATED
         *     * `imported` - IMPORTED
         *     * `calculated` - CALCULATED
         *     * `ai_inferred` - AI_INFERRED
         *     * `unknown` - UNKNOWN
         * @enum {string}
         */
        ProvenanceEnum: "self_reported" | "measured" | "estimated" | "imported" | "calculated" | "ai_inferred" | "unknown";
        RecurringActivity: {
            readonly id: number;
            readonly owner: number;
            type: components["schemas"]["ActivityTypeEnum"];
            /** @description ISO weekdays on which it repeats every week, from 1 (Monday) to 7 (Sunday). */
            weekdays: components["schemas"]["WeekdaysEnum"][];
            /**
             * Format: date
             * @description First local date the rule applies to. Defaults to today.
             */
            starts_on?: string;
            /**
             * Format: date
             * @description Last local date the rule applies to, inclusive. Null means no end.
             */
            ends_on?: string | null;
            /**
             * Format: time
             * @description Local start time in time_zone, as HH:MM or HH:MM:SS without offset.
             */
            start_time: string;
            /** @description IANA time zone of the activity. Defaults to the athlete's time zone. */
            time_zone?: string;
            /** @description Duration in seconds, up to 24 hours. */
            duration_s: number;
            location?: number | null;
            flexibility: components["schemas"]["FlexibilityEnum"];
            /** @description Locked activities cannot be removed, replaced or rescheduled by the planner. */
            is_locked?: boolean;
            /** @description Whether the planner may remove the activity. False when locked. */
            readonly is_removable: boolean;
            /** @description Whether the planner may replace the activity. False when locked. */
            readonly is_replaceable: boolean;
            /** @description Whether the planner may propose another time. False when locked or fixed. */
            readonly is_reschedulable: boolean;
            /** Format: date-time */
            readonly created_at: string;
            /** Format: date-time */
            readonly updated_at: string;
        };
        RestDaysParameters: {
            /** @description ISO weekdays without training, from 1 (Monday) to 7 (Sunday). */
            weekdays: components["schemas"]["WeekdaysEnum"][];
        };
        /**
         * @description * `pull` - Pull
         *     * `push` - Push
         *     * `squat` - Squat
         *     * `hinge` - Hinge
         *     * `lunge` - Lunge
         *     * `rotation` - Rotation
         *     * `anti_rotation` - Anti-rotation
         *     * `carry` - Carry
         *     * `locomotion` - Locomotion
         *     * `hang` - Hang
         *     * `grip` - Grip
         *     * `footwork` - Footwork
         * @enum {string}
         */
        RestrictedMovementPatternsEnum: "pull" | "push" | "squat" | "hinge" | "lunge" | "rotation" | "anti_rotation" | "carry" | "locomotion" | "hang" | "grip" | "footwork";
        /**
         * @description * `success` - Success
         *     * `failure` - Failure
         *     * `denied` - Denied
         * @enum {string}
         */
        ResultEnum: "success" | "failure" | "denied";
        ScheduleConstraint: {
            readonly id: number;
            readonly owner: number;
            /**
             * @description rest_days: days without training. max_duration: maximum training time, once per severity. time_window: when to train.
             *
             *     * `rest_days` - Rest days
             *     * `max_duration` - Maximum duration
             *     * `time_window` - Time window
             */
            type: components["schemas"]["ScheduleConstraintTypeEnum"];
            /**
             * @description hard: the planner must comply. soft: a preference that can yield.
             *
             *     * `hard` - Hard
             *     * `soft` - Soft
             */
            severity: components["schemas"]["ConstraintSeverityEnum"];
            /** @description Parameters of the constraint type. An update replaces all of them. */
            parameters: components["schemas"]["ScheduleConstraintParameters"];
            /** Format: date-time */
            readonly created_at: string;
            /** Format: date-time */
            readonly updated_at: string;
        };
        ScheduleConstraintParameters: components["schemas"]["RestDaysParameters"] | components["schemas"]["MaxDurationParameters"] | components["schemas"]["TimeWindowParameters"];
        /**
         * @description * `rest_days` - Rest days
         *     * `max_duration` - Maximum duration
         *     * `time_window` - Time window
         * @enum {string}
         */
        ScheduleConstraintTypeEnum: "rest_days" | "max_duration" | "time_window";
        SessionUser: {
            id: number;
            username: string;
        };
        /**
         * @description * `french` - Francés
         *     * `uiaa` - UIAA
         *     * `yds` - YDS
         * @enum {string}
         */
        SportGradeSystemEnum: "french" | "uiaa" | "yds";
        /**
         * @description * `ambiguous` - ambiguous
         *     * `nonexistent` - nonexistent
         * @enum {string}
         */
        StartTimeIssueEnum: "ambiguous" | "nonexistent";
        /**
         * @description * `active` - Active
         *     * `achieved` - Achieved
         *     * `abandoned` - Abandoned
         * @enum {string}
         */
        StatusD7aEnum: "active" | "achieved" | "abandoned";
        TemporaryModification: {
            readonly id: number;
            readonly owner: number;
            /** @description Activity it alters. Null cancels every recurring activity in the range; occasional activities are kept. */
            recurring_activity?: number | null;
            /**
             * @description Cancel the occurrences or change some of their values. If several modifications reach the same occurrence, a cancellation wins; otherwise the newest value of each field applies.
             *
             *     * `cancel` - Cancel
             *     * `change` - Change
             */
            action: components["schemas"]["TemporaryModificationActionEnum"];
            /**
             * Format: date
             * @description First local date affected.
             */
            starts_on: string;
            /**
             * Format: date
             * @description Last local date affected, inclusive. Equal to starts_on for a single date.
             */
            ends_on: string;
            /**
             * Format: time
             * @description Temporary start time in the time zone of the activity, without offset. Null keeps the usual one.
             */
            start_time?: string | null;
            /** @description Temporary duration in seconds. Null keeps the usual one. */
            duration_s?: number | null;
            /** @description Temporary location. Null keeps the usual one. */
            location?: number | null;
            /** Format: date-time */
            readonly created_at: string;
            /** Format: date-time */
            readonly updated_at: string;
        };
        /**
         * @description * `cancel` - Cancel
         *     * `change` - Change
         * @enum {string}
         */
        TemporaryModificationActionEnum: "cancel" | "change";
        TimeWindowParameters: {
            /** @description ISO weekdays the window applies to. Defaults to every day. */
            weekdays?: components["schemas"]["WeekdaysEnum"][];
            /**
             * Format: time
             * @description Local start of the window, inclusive.
             */
            start_time: string;
            /**
             * Format: time
             * @description Local end of the window, exclusive. 00:00 means the end of the day.
             */
            end_time: string;
        };
        TrainingPlan: {
            readonly id: number;
            readonly owner: number;
            name: string;
            description?: string;
            /**
             * Format: date
             * @description First civil date of the plan.
             */
            starts_on: string;
            /**
             * Format: date
             * @description Last civil date of the plan, inclusive.
             */
            ends_on: string;
            /**
             * @description Plans start as draft. Activating one archives the active one.
             *
             *     * `draft` - Draft
             *     * `active` - Active
             *     * `archived` - Archived
             */
            readonly status: components["schemas"]["TrainingPlanStatusEnum"];
            /**
             * @description How the plan was created: by hand, from a template or by AI.
             *
             *     * `manual` - Manual
             *     * `template` - Template
             *     * `ai` - AI
             */
            readonly origin: components["schemas"]["TrainingPlanOriginEnum"];
            /** Format: date-time */
            readonly created_at: string;
            /** Format: date-time */
            readonly updated_at: string;
        };
        /**
         * @description * `manual` - Manual
         *     * `template` - Template
         *     * `ai` - AI
         * @enum {string}
         */
        TrainingPlanOriginEnum: "manual" | "template" | "ai";
        /**
         * @description * `draft` - Draft
         *     * `active` - Active
         *     * `archived` - Archived
         * @enum {string}
         */
        TrainingPlanStatusEnum: "draft" | "active" | "archived";
        TrainingSession: {
            readonly id: number;
            readonly owner: number;
            /**
             * Format: int64
             * @description Planned session this one carries out, or null when it was ad hoc.
             */
            planned_session?: number | null;
            /**
             * Format: date
             * @description Civil date of the session. It cannot be in the future.
             */
            date: string;
            /** @description Session duration in seconds. */
            duration_s?: number | null;
            /** @description Session rating of perceived exertion, from 1 to 10. */
            rpe?: number | null;
            /** @description Pain or discomfort noticed during the session. */
            pain_notes?: string;
            /**
             * @description Origin of the values reported in the session and its sets.
             *
             *     * `self_reported` - SELF_REPORTED
             *     * `measured` - MEASURED
             *     * `estimated` - ESTIMATED
             *     * `imported` - IMPORTED
             *     * `calculated` - CALCULATED
             *     * `ai_inferred` - AI_INFERRED
             *     * `unknown` - UNKNOWN
             */
            readonly provenance: components["schemas"]["ProvenanceEnum"];
            /** @description Sets in the order they were performed. Sending them replaces all the sets of the session. */
            sets: components["schemas"]["PerformedSet"][];
            /** Format: date-time */
            readonly created_at: string;
            /** Format: date-time */
            readonly updated_at: string;
        };
        /**
         * @description * `health_data` - Health data
         *     * `external_ai` - External AI
         *     * `external_ai_sensitive_data` - External AI with sensitive data
         * @enum {string}
         */
        Type482Enum: "health_data" | "external_ai" | "external_ai_sensitive_data";
        /**
         * @description * `metric` - Metric
         *     * `imperial` - Imperial
         * @enum {string}
         */
        UnitSystemEnum: "metric" | "imperial";
        /**
         * @description * `1` - Monday
         *     * `2` - Tuesday
         *     * `3` - Wednesday
         *     * `4` - Thursday
         *     * `5` - Friday
         *     * `6` - Saturday
         *     * `7` - Sunday
         * @enum {integer}
         */
        WeekdaysEnum: 1 | 2 | 3 | 4 | 5 | 6 | 7;
        /**
         * @description * `low` - Low
         *     * `moderate` - Moderate
         *     * `high` - High
         * @enum {string}
         */
        WeeklyTrainingIntensityEnum: "low" | "moderate" | "high";
    };
    responses: never;
    parameters: never;
    requestBodies: never;
    headers: never;
    pathItems: never;
}
export type $defs = Record<string, never>;
export interface operations {
    activity_activities_list: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["GeneralActivity"][];
                };
            };
        };
    };
    activity_activities_create: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["GeneralActivity"];
                "application/x-www-form-urlencoded": components["schemas"]["GeneralActivity"];
                "multipart/form-data": components["schemas"]["GeneralActivity"];
            };
        };
        responses: {
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["GeneralActivity"];
                };
            };
        };
    };
    activity_activities_retrieve: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este general activity. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["GeneralActivity"];
                };
            };
        };
    };
    activity_activities_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este general activity. */
                id: number;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["GeneralActivity"];
                "application/x-www-form-urlencoded": components["schemas"]["GeneralActivity"];
                "multipart/form-data": components["schemas"]["GeneralActivity"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["GeneralActivity"];
                };
            };
        };
    };
    activity_activities_destroy: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este general activity. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description No response body */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
        };
    };
    activity_activities_partial_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este general activity. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: {
            content: {
                "application/json": components["schemas"]["PatchedGeneralActivity"];
                "application/x-www-form-urlencoded": components["schemas"]["PatchedGeneralActivity"];
                "multipart/form-data": components["schemas"]["PatchedGeneralActivity"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["GeneralActivity"];
                };
            };
        };
    };
    audit_events_list: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AuditEvent"][];
                };
            };
        };
    };
    audit_events_retrieve: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este audit event. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AuditEvent"];
                };
            };
        };
    };
    auth_csrf_retrieve: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CsrfToken"];
                };
            };
        };
    };
    auth_delete_account_create: {
        parameters: {
            query?: never;
            header: {
                /** @description Token from GET /api/auth/csrf or the latest successful login. */
                "X-CSRFToken": string;
            };
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["AccountDeletion"];
                "application/x-www-form-urlencoded": components["schemas"]["AccountDeletion"];
                "multipart/form-data": components["schemas"]["AccountDeletion"];
            };
        };
        responses: {
            /** @description No response body */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorDetail"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorDetail"];
                };
            };
        };
    };
    auth_login_create: {
        parameters: {
            query?: never;
            header: {
                /** @description Token from GET /api/auth/csrf or the latest successful login. */
                "X-CSRFToken": string;
            };
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["Credentials"];
                "application/x-www-form-urlencoded": components["schemas"]["Credentials"];
                "multipart/form-data": components["schemas"]["Credentials"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["LoginResponse"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorDetail"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorDetail"];
                };
            };
            429: {
                headers: {
                    /** @description Seconds before the next login attempt is allowed. */
                    "Retry-After"?: number;
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorDetail"];
                };
            };
            503: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorDetail"];
                };
            };
        };
    };
    auth_logout_create: {
        parameters: {
            query?: never;
            header: {
                /** @description Token from GET /api/auth/csrf or the latest successful login. */
                "X-CSRFToken": string;
            };
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description No response body */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorDetail"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorDetail"];
                };
            };
        };
    };
    auth_me_retrieve: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["SessionUser"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorDetail"];
                };
            };
        };
    };
    availability_exceptions_list: {
        parameters: {
            query?: {
                /** @description Include only the entries of this piece of equipment. */
                equipment_item?: number;
                /** @description Include only the entries of this location, without those of its equipment. */
                location?: number;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AvailabilityException"][];
                };
            };
        };
    };
    availability_exceptions_create: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["AvailabilityException"];
                "application/x-www-form-urlencoded": components["schemas"]["AvailabilityException"];
                "multipart/form-data": components["schemas"]["AvailabilityException"];
            };
        };
        responses: {
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AvailabilityException"];
                };
            };
        };
    };
    availability_exceptions_retrieve: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este availability exception. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AvailabilityException"];
                };
            };
        };
    };
    availability_exceptions_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este availability exception. */
                id: number;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["AvailabilityException"];
                "application/x-www-form-urlencoded": components["schemas"]["AvailabilityException"];
                "multipart/form-data": components["schemas"]["AvailabilityException"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AvailabilityException"];
                };
            };
        };
    };
    availability_exceptions_destroy: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este availability exception. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description No response body */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
        };
    };
    availability_exceptions_partial_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este availability exception. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: {
            content: {
                "application/json": components["schemas"]["PatchedAvailabilityException"];
                "application/x-www-form-urlencoded": components["schemas"]["PatchedAvailabilityException"];
                "multipart/form-data": components["schemas"]["PatchedAvailabilityException"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AvailabilityException"];
                };
            };
        };
    };
    availability_windows_list: {
        parameters: {
            query?: {
                /** @description Include only the entries of this piece of equipment. */
                equipment_item?: number;
                /** @description Include only the entries of this location, without those of its equipment. */
                location?: number;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AvailabilityWindow"][];
                };
            };
        };
    };
    availability_windows_create: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["AvailabilityWindow"];
                "application/x-www-form-urlencoded": components["schemas"]["AvailabilityWindow"];
                "multipart/form-data": components["schemas"]["AvailabilityWindow"];
            };
        };
        responses: {
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AvailabilityWindow"];
                };
            };
            409: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AvailabilityConflict"];
                };
            };
        };
    };
    availability_windows_retrieve: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este availability window. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AvailabilityWindow"];
                };
            };
        };
    };
    availability_windows_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este availability window. */
                id: number;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["AvailabilityWindow"];
                "application/x-www-form-urlencoded": components["schemas"]["AvailabilityWindow"];
                "multipart/form-data": components["schemas"]["AvailabilityWindow"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AvailabilityWindow"];
                };
            };
            409: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AvailabilityConflict"];
                };
            };
        };
    };
    availability_windows_destroy: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este availability window. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description No response body */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
        };
    };
    availability_windows_partial_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este availability window. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: {
            content: {
                "application/json": components["schemas"]["PatchedAvailabilityWindow"];
                "application/x-www-form-urlencoded": components["schemas"]["PatchedAvailabilityWindow"];
                "multipart/form-data": components["schemas"]["PatchedAvailabilityWindow"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AvailabilityWindow"];
                };
            };
            409: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AvailabilityConflict"];
                };
            };
        };
    };
    climbing_sessions_list: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ClimbingSession"][];
                };
            };
        };
    };
    climbing_sessions_create: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ClimbingSession"];
                "application/x-www-form-urlencoded": components["schemas"]["ClimbingSession"];
                "multipart/form-data": components["schemas"]["ClimbingSession"];
            };
        };
        responses: {
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ClimbingSession"];
                };
            };
        };
    };
    climbing_sessions_retrieve: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este climbing session. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ClimbingSession"];
                };
            };
        };
    };
    climbing_sessions_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este climbing session. */
                id: number;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ClimbingSession"];
                "application/x-www-form-urlencoded": components["schemas"]["ClimbingSession"];
                "multipart/form-data": components["schemas"]["ClimbingSession"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ClimbingSession"];
                };
            };
        };
    };
    climbing_sessions_destroy: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este climbing session. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description No response body */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
        };
    };
    climbing_sessions_partial_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este climbing session. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: {
            content: {
                "application/json": components["schemas"]["PatchedClimbingSession"];
                "application/x-www-form-urlencoded": components["schemas"]["PatchedClimbingSession"];
                "multipart/form-data": components["schemas"]["PatchedClimbingSession"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ClimbingSession"];
                };
            };
        };
    };
    consents_list: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ConsentState"][];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorDetail"];
                };
            };
        };
    };
    consents_grant_create: {
        parameters: {
            query?: never;
            header: {
                /** @description Token from GET /api/auth/csrf or the latest successful login. */
                "X-CSRFToken": string;
            };
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["GrantConsent"];
                "application/x-www-form-urlencoded": components["schemas"]["GrantConsent"];
                "multipart/form-data": components["schemas"]["GrantConsent"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ConsentState"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorDetail"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorDetail"];
                };
            };
            409: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorDetail"];
                };
            };
        };
    };
    consents_revoke_create: {
        parameters: {
            query?: never;
            header: {
                /** @description Token from GET /api/auth/csrf or the latest successful login. */
                "X-CSRFToken": string;
            };
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ConsentType"];
                "application/x-www-form-urlencoded": components["schemas"]["ConsentType"];
                "multipart/form-data": components["schemas"]["ConsentType"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ConsentState"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorDetail"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorDetail"];
                };
            };
        };
    };
    equipment_items_list: {
        parameters: {
            query?: {
                /** @description Include only the equipment at this location. */
                location?: number;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["EquipmentItem"][];
                };
            };
        };
    };
    equipment_items_create: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["EquipmentItem"];
                "application/x-www-form-urlencoded": components["schemas"]["EquipmentItem"];
                "multipart/form-data": components["schemas"]["EquipmentItem"];
            };
        };
        responses: {
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["EquipmentItem"];
                };
            };
        };
    };
    equipment_items_retrieve: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este equipment item. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["EquipmentItem"];
                };
            };
        };
    };
    equipment_items_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este equipment item. */
                id: number;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["EquipmentItem"];
                "application/x-www-form-urlencoded": components["schemas"]["EquipmentItem"];
                "multipart/form-data": components["schemas"]["EquipmentItem"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["EquipmentItem"];
                };
            };
        };
    };
    equipment_items_destroy: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este equipment item. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description No response body */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
        };
    };
    equipment_items_partial_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este equipment item. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: {
            content: {
                "application/json": components["schemas"]["PatchedEquipmentItem"];
                "application/x-www-form-urlencoded": components["schemas"]["PatchedEquipmentItem"];
                "multipart/form-data": components["schemas"]["PatchedEquipmentItem"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["EquipmentItem"];
                };
            };
        };
    };
    equipment_types_list: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["EquipmentType"][];
                };
            };
        };
    };
    equipment_types_create: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["EquipmentType"];
                "application/x-www-form-urlencoded": components["schemas"]["EquipmentType"];
                "multipart/form-data": components["schemas"]["EquipmentType"];
            };
        };
        responses: {
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["EquipmentType"];
                };
            };
        };
    };
    equipment_types_retrieve: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este equipment type. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["EquipmentType"];
                };
            };
        };
    };
    equipment_types_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este equipment type. */
                id: number;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["EquipmentType"];
                "application/x-www-form-urlencoded": components["schemas"]["EquipmentType"];
                "multipart/form-data": components["schemas"]["EquipmentType"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["EquipmentType"];
                };
            };
        };
    };
    equipment_types_destroy: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este equipment type. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description No response body */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            409: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorDetail"];
                };
            };
        };
    };
    equipment_types_partial_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este equipment type. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: {
            content: {
                "application/json": components["schemas"]["PatchedEquipmentType"];
                "application/x-www-form-urlencoded": components["schemas"]["PatchedEquipmentType"];
                "multipart/form-data": components["schemas"]["PatchedEquipmentType"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["EquipmentType"];
                };
            };
        };
    };
    exercises_list: {
        parameters: {
            query?: {
                /**
                 * @description Match a primary or secondary capacity.
                 *
                 *     * `strength` - Strength
                 *     * `finger_strength` - Finger strength
                 *     * `power` - Power
                 *     * `endurance` - Endurance
                 *     * `power_endurance` - Power endurance
                 *     * `mobility` - Mobility
                 *     * `stability` - Stability
                 *     * `technique` - Technique
                 */
                capacity?: "strength" | "finger_strength" | "power" | "endurance" | "power_endurance" | "mobility" | "stability" | "technique";
                /**
                 * @description Override the profile language. Missing English content falls back to Spanish.
                 *
                 *     * `es` - es
                 *     * `en` - en
                 */
                language?: "es" | "en";
                /**
                 * @description Match a movement pattern.
                 *
                 *     * `pull` - Pull
                 *     * `push` - Push
                 *     * `squat` - Squat
                 *     * `hinge` - Hinge
                 *     * `lunge` - Lunge
                 *     * `rotation` - Rotation
                 *     * `anti_rotation` - Anti-rotation
                 *     * `carry` - Carry
                 *     * `locomotion` - Locomotion
                 *     * `hang` - Hang
                 *     * `grip` - Grip
                 *     * `footwork` - Footwork
                 */
                pattern?: "pull" | "push" | "squat" | "hinge" | "lunge" | "rotation" | "anti_rotation" | "carry" | "locomotion" | "hang" | "grip" | "footwork";
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["Exercise"][];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
        };
    };
    health_retrieve: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HealthResponse"];
                };
            };
            503: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HealthResponse"];
                };
            };
        };
    };
    locations_list: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["Location"][];
                };
            };
        };
    };
    locations_create: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["Location"];
                "application/x-www-form-urlencoded": components["schemas"]["Location"];
                "multipart/form-data": components["schemas"]["Location"];
            };
        };
        responses: {
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["Location"];
                };
            };
        };
    };
    locations_retrieve: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este location. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["Location"];
                };
            };
        };
    };
    locations_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este location. */
                id: number;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["Location"];
                "application/x-www-form-urlencoded": components["schemas"]["Location"];
                "multipart/form-data": components["schemas"]["Location"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["Location"];
                };
            };
        };
    };
    locations_destroy: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este location. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description No response body */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
        };
    };
    locations_partial_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este location. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: {
            content: {
                "application/json": components["schemas"]["PatchedLocation"];
                "application/x-www-form-urlencoded": components["schemas"]["PatchedLocation"];
                "multipart/form-data": components["schemas"]["PatchedLocation"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["Location"];
                };
            };
        };
    };
    privacy_exports_create: {
        parameters: {
            query?: never;
            header: {
                /** @description Token from GET /api/auth/csrf or the latest successful login. */
                "X-CSRFToken": string;
            };
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            202: {
                headers: {
                    Location?: string;
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["PersonalExport"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorDetail"];
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorDetail"];
                };
            };
            503: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorDetail"];
                };
            };
        };
    };
    privacy_exports_retrieve: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                export_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["PersonalExport"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorDetail"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorDetail"];
                };
            };
        };
    };
    privacy_exports_download_retrieve: {
        parameters: {
            query: {
                token: string;
            };
            header?: never;
            path: {
                export_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    "Content-Disposition"?: string;
                    [name: string]: unknown;
                };
                content: {
                    "application/json": string;
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorDetail"];
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ErrorDetail"];
                };
            };
        };
    };
    profile_retrieve: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AthleteProfile"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
        };
    };
    profile_partial_update: {
        parameters: {
            query?: never;
            header: {
                /** @description Token from GET /api/auth/csrf or the latest successful login. */
                "X-CSRFToken": string;
            };
            path?: never;
            cookie?: never;
        };
        requestBody?: {
            content: {
                "application/json": components["schemas"]["PatchedAthleteProfile"];
                "application/x-www-form-urlencoded": components["schemas"]["PatchedAthleteProfile"];
                "multipart/form-data": components["schemas"]["PatchedAthleteProfile"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AthleteProfile"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
        };
    };
    profile_capabilities_list: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CapabilityState"][];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
        };
    };
    profile_capabilities_measurements_list: {
        parameters: {
            query?: {
                date_from?: string;
                date_to?: string;
                /**
                 * @description * `finger_strength` - Finger strength
                 *     * `pull` - Pull
                 *     * `push` - Push
                 *     * `endurance` - Endurance
                 *     * `power` - Power
                 *     * `mobility` - Mobility
                 *     * `technique` - Technique
                 */
                dimension?: "finger_strength" | "pull" | "push" | "endurance" | "power" | "mobility" | "technique";
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CapabilityMeasurement"][];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
        };
    };
    profile_capabilities_measurements_create: {
        parameters: {
            query?: never;
            header: {
                /** @description Token from GET /api/auth/csrf or the latest successful login. */
                "X-CSRFToken": string;
            };
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["CapabilityMeasurement"];
                "application/x-www-form-urlencoded": components["schemas"]["CapabilityMeasurement"];
                "multipart/form-data": components["schemas"]["CapabilityMeasurement"];
            };
        };
        responses: {
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["CapabilityMeasurement"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
        };
    };
    profile_exercise_preferences_list: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ExercisePreference"][];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
        };
    };
    profile_exercise_preferences_create: {
        parameters: {
            query?: never;
            header: {
                /** @description Token from GET /api/auth/csrf or the latest successful login. */
                "X-CSRFToken": string;
            };
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ExercisePreference"];
                "application/x-www-form-urlencoded": components["schemas"]["ExercisePreference"];
                "multipart/form-data": components["schemas"]["ExercisePreference"];
            };
        };
        responses: {
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ExercisePreference"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
        };
    };
    profile_exercise_preferences_retrieve: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ExercisePreference"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
        };
    };
    profile_exercise_preferences_destroy: {
        parameters: {
            query?: never;
            header: {
                /** @description Token from GET /api/auth/csrf or the latest successful login. */
                "X-CSRFToken": string;
            };
            path: {
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description No response body */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
        };
    };
    profile_exercise_preferences_partial_update: {
        parameters: {
            query?: never;
            header: {
                /** @description Token from GET /api/auth/csrf or the latest successful login. */
                "X-CSRFToken": string;
            };
            path: {
                id: number;
            };
            cookie?: never;
        };
        requestBody?: {
            content: {
                "application/json": components["schemas"]["PatchedExercisePreference"];
                "application/x-www-form-urlencoded": components["schemas"]["PatchedExercisePreference"];
                "multipart/form-data": components["schemas"]["PatchedExercisePreference"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ExercisePreference"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
        };
    };
    profile_goals_list: {
        parameters: {
            query?: {
                /**
                 * @description * `active` - Active
                 *     * `achieved` - Achieved
                 *     * `abandoned` - Abandoned
                 */
                status?: "active" | "achieved" | "abandoned";
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AthleteGoal"][];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
        };
    };
    profile_goals_create: {
        parameters: {
            query?: never;
            header: {
                /** @description Token from GET /api/auth/csrf or the latest successful login. */
                "X-CSRFToken": string;
            };
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["AthleteGoal"];
                "application/x-www-form-urlencoded": components["schemas"]["AthleteGoal"];
                "multipart/form-data": components["schemas"]["AthleteGoal"];
            };
        };
        responses: {
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AthleteGoal"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            409: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AthleteGoalConflict"];
                };
            };
        };
    };
    profile_goals_partial_update: {
        parameters: {
            query?: never;
            header: {
                /** @description Token from GET /api/auth/csrf or the latest successful login. */
                "X-CSRFToken": string;
            };
            path: {
                id: number;
            };
            cookie?: never;
        };
        requestBody?: {
            content: {
                "application/json": components["schemas"]["PatchedAthleteGoalUpdate"];
                "application/x-www-form-urlencoded": components["schemas"]["PatchedAthleteGoalUpdate"];
                "multipart/form-data": components["schemas"]["PatchedAthleteGoalUpdate"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AthleteGoal"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            409: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AthleteGoalConflict"];
                };
            };
        };
    };
    profile_injuries_list: {
        parameters: {
            query?: {
                /**
                 * @description * `active` - Active
                 *     * `recovering` - Recovering
                 *     * `resolved` - Resolved
                 */
                status?: "active" | "recovering" | "resolved";
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["Injury"][];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
        };
    };
    profile_injuries_create: {
        parameters: {
            query?: never;
            header: {
                /** @description Token from GET /api/auth/csrf or the latest successful login. */
                "X-CSRFToken": string;
            };
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["Injury"];
                "application/x-www-form-urlencoded": components["schemas"]["Injury"];
                "multipart/form-data": components["schemas"]["Injury"];
            };
        };
        responses: {
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["Injury"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
        };
    };
    profile_injuries_retrieve: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["Injury"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
        };
    };
    profile_injuries_partial_update: {
        parameters: {
            query?: never;
            header: {
                /** @description Token from GET /api/auth/csrf or the latest successful login. */
                "X-CSRFToken": string;
            };
            path: {
                id: number;
            };
            cookie?: never;
        };
        requestBody?: {
            content: {
                "application/json": components["schemas"]["PatchedInjury"];
                "application/x-www-form-urlencoded": components["schemas"]["PatchedInjury"];
                "multipart/form-data": components["schemas"]["PatchedInjury"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["Injury"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            404: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
        };
    };
    profile_measurements_list: {
        parameters: {
            query?: {
                /** @description Include measurements on or after this date. */
                date_from?: string;
                /** @description Include measurements on or before this date. */
                date_to?: string;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["BodyMeasurement"][];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
        };
    };
    profile_measurements_create: {
        parameters: {
            query?: never;
            header: {
                /** @description Token from GET /api/auth/csrf or the latest successful login. */
                "X-CSRFToken": string;
            };
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["BodyMeasurement"];
                "application/x-www-form-urlencoded": components["schemas"]["BodyMeasurement"];
                "multipart/form-data": components["schemas"]["BodyMeasurement"];
            };
        };
        responses: {
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["BodyMeasurement"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
        };
    };
    profile_preferences_retrieve: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AthletePreferences"];
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
        };
    };
    profile_preferences_partial_update: {
        parameters: {
            query?: never;
            header: {
                /** @description Token from GET /api/auth/csrf or the latest successful login. */
                "X-CSRFToken": string;
            };
            path?: never;
            cookie?: never;
        };
        requestBody?: {
            content: {
                "application/json": components["schemas"]["PatchedAthletePreferences"];
                "application/x-www-form-urlencoded": components["schemas"]["PatchedAthletePreferences"];
                "multipart/form-data": components["schemas"]["PatchedAthletePreferences"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AthletePreferences"];
                };
            };
            400: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            401: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
            403: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": {
                        [key: string]: unknown;
                    };
                };
            };
        };
    };
    schedule_constraints_list: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ScheduleConstraint"][];
                };
            };
        };
    };
    schedule_constraints_create: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ScheduleConstraint"];
                "application/x-www-form-urlencoded": components["schemas"]["ScheduleConstraint"];
                "multipart/form-data": components["schemas"]["ScheduleConstraint"];
            };
        };
        responses: {
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ScheduleConstraint"];
                };
            };
        };
    };
    schedule_constraints_retrieve: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este schedule constraint. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ScheduleConstraint"];
                };
            };
        };
    };
    schedule_constraints_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este schedule constraint. */
                id: number;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ScheduleConstraint"];
                "application/x-www-form-urlencoded": components["schemas"]["ScheduleConstraint"];
                "multipart/form-data": components["schemas"]["ScheduleConstraint"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ScheduleConstraint"];
                };
            };
        };
    };
    schedule_constraints_destroy: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este schedule constraint. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description No response body */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
        };
    };
    schedule_constraints_partial_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este schedule constraint. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: {
            content: {
                "application/json": components["schemas"]["PatchedScheduleConstraint"];
                "application/x-www-form-urlencoded": components["schemas"]["PatchedScheduleConstraint"];
                "multipart/form-data": components["schemas"]["PatchedScheduleConstraint"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ScheduleConstraint"];
                };
            };
        };
    };
    schedule_free_time_retrieve: {
        parameters: {
            query: {
                /** @description Date in the athlete's time zone. */
                date: string;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["FreeTime"];
                };
            };
        };
    };
    schedule_occasional_activities_list: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["OccasionalActivity"][];
                };
            };
        };
    };
    schedule_occasional_activities_create: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["OccasionalActivity"];
                "application/x-www-form-urlencoded": components["schemas"]["OccasionalActivity"];
                "multipart/form-data": components["schemas"]["OccasionalActivity"];
            };
        };
        responses: {
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["OccasionalActivity"];
                };
            };
        };
    };
    schedule_occasional_activities_retrieve: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este occasional activity. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["OccasionalActivity"];
                };
            };
        };
    };
    schedule_occasional_activities_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este occasional activity. */
                id: number;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["OccasionalActivity"];
                "application/x-www-form-urlencoded": components["schemas"]["OccasionalActivity"];
                "multipart/form-data": components["schemas"]["OccasionalActivity"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["OccasionalActivity"];
                };
            };
        };
    };
    schedule_occasional_activities_destroy: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este occasional activity. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description No response body */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
        };
    };
    schedule_occasional_activities_partial_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este occasional activity. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: {
            content: {
                "application/json": components["schemas"]["PatchedOccasionalActivity"];
                "application/x-www-form-urlencoded": components["schemas"]["PatchedOccasionalActivity"];
                "multipart/form-data": components["schemas"]["PatchedOccasionalActivity"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["OccasionalActivity"];
                };
            };
        };
    };
    schedule_occurrences_list: {
        parameters: {
            query: {
                /** @description Last date, inclusive. The range covers up to 92 days. */
                ends_on: string;
                /** @description First date, in the athlete's time zone. */
                starts_on: string;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["Occurrence"][];
                };
            };
        };
    };
    schedule_recurring_activities_list: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RecurringActivity"][];
                };
            };
        };
    };
    schedule_recurring_activities_create: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["RecurringActivity"];
                "application/x-www-form-urlencoded": components["schemas"]["RecurringActivity"];
                "multipart/form-data": components["schemas"]["RecurringActivity"];
            };
        };
        responses: {
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RecurringActivity"];
                };
            };
        };
    };
    schedule_recurring_activities_retrieve: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este recurring activity. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RecurringActivity"];
                };
            };
        };
    };
    schedule_recurring_activities_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este recurring activity. */
                id: number;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["RecurringActivity"];
                "application/x-www-form-urlencoded": components["schemas"]["RecurringActivity"];
                "multipart/form-data": components["schemas"]["RecurringActivity"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RecurringActivity"];
                };
            };
        };
    };
    schedule_recurring_activities_destroy: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este recurring activity. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description No response body */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
        };
    };
    schedule_recurring_activities_partial_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este recurring activity. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: {
            content: {
                "application/json": components["schemas"]["PatchedRecurringActivity"];
                "application/x-www-form-urlencoded": components["schemas"]["PatchedRecurringActivity"];
                "multipart/form-data": components["schemas"]["PatchedRecurringActivity"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RecurringActivity"];
                };
            };
        };
    };
    schedule_temporary_modifications_list: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TemporaryModification"][];
                };
            };
        };
    };
    schedule_temporary_modifications_create: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["TemporaryModification"];
                "application/x-www-form-urlencoded": components["schemas"]["TemporaryModification"];
                "multipart/form-data": components["schemas"]["TemporaryModification"];
            };
        };
        responses: {
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TemporaryModification"];
                };
            };
        };
    };
    schedule_temporary_modifications_retrieve: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este temporary modification. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TemporaryModification"];
                };
            };
        };
    };
    schedule_temporary_modifications_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este temporary modification. */
                id: number;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["TemporaryModification"];
                "application/x-www-form-urlencoded": components["schemas"]["TemporaryModification"];
                "multipart/form-data": components["schemas"]["TemporaryModification"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TemporaryModification"];
                };
            };
        };
    };
    schedule_temporary_modifications_destroy: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este temporary modification. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description No response body */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
        };
    };
    schedule_temporary_modifications_partial_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este temporary modification. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: {
            content: {
                "application/json": components["schemas"]["PatchedTemporaryModification"];
                "application/x-www-form-urlencoded": components["schemas"]["PatchedTemporaryModification"];
                "multipart/form-data": components["schemas"]["PatchedTemporaryModification"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TemporaryModification"];
                };
            };
        };
    };
    training_plans_list: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TrainingPlan"][];
                };
            };
        };
    };
    training_plans_create: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["TrainingPlan"];
                "application/x-www-form-urlencoded": components["schemas"]["TrainingPlan"];
                "multipart/form-data": components["schemas"]["TrainingPlan"];
            };
        };
        responses: {
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TrainingPlan"];
                };
            };
        };
    };
    training_plans_retrieve: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TrainingPlan"];
                };
            };
        };
    };
    training_plans_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["TrainingPlan"];
                "application/x-www-form-urlencoded": components["schemas"]["TrainingPlan"];
                "multipart/form-data": components["schemas"]["TrainingPlan"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TrainingPlan"];
                };
            };
        };
    };
    training_plans_destroy: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description No response body */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
        };
    };
    training_plans_partial_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody?: {
            content: {
                "application/json": components["schemas"]["PatchedTrainingPlan"];
                "application/x-www-form-urlencoded": components["schemas"]["PatchedTrainingPlan"];
                "multipart/form-data": components["schemas"]["PatchedTrainingPlan"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TrainingPlan"];
                };
            };
        };
    };
    training_plans_activate_create: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TrainingPlan"];
                };
            };
        };
    };
    training_plans_phases_list: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                plan_pk: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["PlanPhase"][];
                };
            };
        };
    };
    training_plans_phases_create: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                plan_pk: number;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["PlanPhase"];
                "application/x-www-form-urlencoded": components["schemas"]["PlanPhase"];
                "multipart/form-data": components["schemas"]["PlanPhase"];
            };
        };
        responses: {
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["PlanPhase"];
                };
            };
        };
    };
    training_plans_phases_retrieve: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
                plan_pk: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["PlanPhase"];
                };
            };
        };
    };
    training_plans_phases_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
                plan_pk: number;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["PlanPhase"];
                "application/x-www-form-urlencoded": components["schemas"]["PlanPhase"];
                "multipart/form-data": components["schemas"]["PlanPhase"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["PlanPhase"];
                };
            };
        };
    };
    training_plans_phases_destroy: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
                plan_pk: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description No response body */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
        };
    };
    training_plans_phases_partial_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
                plan_pk: number;
            };
            cookie?: never;
        };
        requestBody?: {
            content: {
                "application/json": components["schemas"]["PatchedPlanPhase"];
                "application/x-www-form-urlencoded": components["schemas"]["PatchedPlanPhase"];
                "multipart/form-data": components["schemas"]["PatchedPlanPhase"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["PlanPhase"];
                };
            };
        };
    };
    training_plans_sessions_list: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                plan_pk: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["PlannedSession"][];
                };
            };
        };
    };
    training_plans_sessions_create: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                plan_pk: number;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["PlannedSession"];
                "application/x-www-form-urlencoded": components["schemas"]["PlannedSession"];
                "multipart/form-data": components["schemas"]["PlannedSession"];
            };
        };
        responses: {
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["PlannedSession"];
                };
            };
        };
    };
    training_plans_sessions_retrieve: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
                plan_pk: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["PlannedSession"];
                };
            };
        };
    };
    training_plans_sessions_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
                plan_pk: number;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["PlannedSession"];
                "application/x-www-form-urlencoded": components["schemas"]["PlannedSession"];
                "multipart/form-data": components["schemas"]["PlannedSession"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["PlannedSession"];
                };
            };
        };
    };
    training_plans_sessions_destroy: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
                plan_pk: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description No response body */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
        };
    };
    training_plans_sessions_partial_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
                plan_pk: number;
            };
            cookie?: never;
        };
        requestBody?: {
            content: {
                "application/json": components["schemas"]["PatchedPlannedSession"];
                "application/x-www-form-urlencoded": components["schemas"]["PatchedPlannedSession"];
                "multipart/form-data": components["schemas"]["PatchedPlannedSession"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["PlannedSession"];
                };
            };
        };
    };
    training_plans_sessions_prescriptions_list: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                plan_pk: number;
                session_pk: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["PrescribedExercise"][];
                };
            };
        };
    };
    training_plans_sessions_prescriptions_create: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                plan_pk: number;
                session_pk: number;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["PrescribedExercise"];
                "application/x-www-form-urlencoded": components["schemas"]["PrescribedExercise"];
                "multipart/form-data": components["schemas"]["PrescribedExercise"];
            };
        };
        responses: {
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["PrescribedExercise"];
                };
            };
        };
    };
    training_plans_sessions_prescriptions_retrieve: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
                plan_pk: number;
                session_pk: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["PrescribedExercise"];
                };
            };
        };
    };
    training_plans_sessions_prescriptions_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
                plan_pk: number;
                session_pk: number;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["PrescribedExercise"];
                "application/x-www-form-urlencoded": components["schemas"]["PrescribedExercise"];
                "multipart/form-data": components["schemas"]["PrescribedExercise"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["PrescribedExercise"];
                };
            };
        };
    };
    training_plans_sessions_prescriptions_destroy: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
                plan_pk: number;
                session_pk: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description No response body */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
        };
    };
    training_plans_sessions_prescriptions_partial_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                id: string;
                plan_pk: number;
                session_pk: number;
            };
            cookie?: never;
        };
        requestBody?: {
            content: {
                "application/json": components["schemas"]["PatchedPrescribedExercise"];
                "application/x-www-form-urlencoded": components["schemas"]["PatchedPrescribedExercise"];
                "multipart/form-data": components["schemas"]["PatchedPrescribedExercise"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["PrescribedExercise"];
                };
            };
        };
    };
    training_plans_sessions_prescriptions_order_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                plan_pk: number;
                session_pk: number;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["PrescriptionOrder"];
                "application/x-www-form-urlencoded": components["schemas"]["PrescriptionOrder"];
                "multipart/form-data": components["schemas"]["PrescriptionOrder"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["PrescribedExercise"][];
                };
            };
        };
    };
    training_sessions_list: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TrainingSession"][];
                };
            };
        };
    };
    training_sessions_create: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["TrainingSession"];
                "application/x-www-form-urlencoded": components["schemas"]["TrainingSession"];
                "multipart/form-data": components["schemas"]["TrainingSession"];
            };
        };
        responses: {
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TrainingSession"];
                };
            };
        };
    };
    training_sessions_retrieve: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este training session. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TrainingSession"];
                };
            };
        };
    };
    training_sessions_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este training session. */
                id: number;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["TrainingSession"];
                "application/x-www-form-urlencoded": components["schemas"]["TrainingSession"];
                "multipart/form-data": components["schemas"]["TrainingSession"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TrainingSession"];
                };
            };
        };
    };
    training_sessions_destroy: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este training session. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description No response body */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
        };
    };
    training_sessions_partial_update: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                /** @description Un valor de entero único que identifique este training session. */
                id: number;
            };
            cookie?: never;
        };
        requestBody?: {
            content: {
                "application/json": components["schemas"]["PatchedTrainingSession"];
                "application/x-www-form-urlencoded": components["schemas"]["PatchedTrainingSession"];
                "multipart/form-data": components["schemas"]["PatchedTrainingSession"];
            };
        };
        responses: {
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TrainingSession"];
                };
            };
        };
    };
}
