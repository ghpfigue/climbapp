/**
 * This file was auto-generated from backend/openapi.json.
 * Do not make direct changes to the file.
 * Run `npm run generate:api` to regenerate.
 */

export interface paths {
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
}
export type webhooks = Record<string, never>;
export interface components {
    schemas: {
        AthletePreferences: {
            language?: components["schemas"]["LanguageEnum"];
            time_zone?: string;
            unit_system?: components["schemas"]["UnitSystemEnum"];
            boulder_grade_system?: components["schemas"]["BoulderGradeSystemEnum"];
            sport_grade_system?: components["schemas"]["SportGradeSystemEnum"];
        };
        /**
         * @description * `fontainebleau` - Fontainebleau
         *     * `v_scale` - V scale
         * @enum {string}
         */
        BoulderGradeSystemEnum: "fontainebleau" | "v_scale";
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
        Credentials: {
            username: string;
            password: string;
        };
        CsrfToken: {
            csrf_token: string;
        };
        ErrorDetail: {
            detail: string;
        };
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
        PatchedAthletePreferences: {
            language?: components["schemas"]["LanguageEnum"];
            time_zone?: string;
            unit_system?: components["schemas"]["UnitSystemEnum"];
            boulder_grade_system?: components["schemas"]["BoulderGradeSystemEnum"];
            sport_grade_system?: components["schemas"]["SportGradeSystemEnum"];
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
    };
    responses: never;
    parameters: never;
    requestBodies: never;
    headers: never;
    pathItems: never;
}
export type $defs = Record<string, never>;
export interface operations {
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
}
