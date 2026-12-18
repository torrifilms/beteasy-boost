<?php
/**
 * Добавь этот код в functions.php темы
 * Регистрирует meta-поля команд, чтобы REST API мог их обновлять
 */
add_action('init', function () {
    $fields = [
        'team_game', 'team_country', 'team_founded', 'team_prize',
        'team_majors', 'team_winrate', 'team_roster', 'team_coach', 'team_matches',
    ];
    foreach ($fields as $key) {
        register_post_meta('page', $key, [
            'show_in_rest' => true,
            'single'       => true,
            'type'         => 'string',
            'auth_callback' => function () {
                return current_user_can('edit_posts');
            },
        ]);
    }
});
