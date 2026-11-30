<!--

* create a simple form that takes an email
* post {email:<input>} to <base_url>/api/session/otp, this will send an email to the given address.
* The address contains a link to <base_url>/login?otp=<token>
* So when a token is posted to that page, this token should sent via GET request to <base_url>/api/session/validate/<token>, this returns something like {"session_id":"4f8d9dba-3e76-442e-8f80-98c9a60c0c97","expiration":"2026-11-30T19:01:47.091941","user":{"email":"stephan.richter@uni-jena.de","name":"stephan.richter@uni-jena.de","projects":[],"is_admin":true}}
* from that data, extract the session_id and set it as cookie
* the get and post methods in lib/api.svelte.js take care, that these credentials are sent to the backend with each request

-->

<script>
    let email = $state("");
</script>

<fieldset>
    <legend>OTP</legend>
    <label>
    	<input bind:value={email} type="text"/>
        Email
    </label>
</fieldset>