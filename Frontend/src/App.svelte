<script>
    import { Router, Route } from 'svelte-tiny-router';
    import Batches from './components/Batches.svelte';
    import { user, logout } from './lib/user.svelte';
    import Hello from './components/Hello.svelte';
    import Login from './components/Login.svelte';
    import Projects from './routes/Projects.svelte';
    import Profile from './components/Profile.svelte';

    let signInEmail = $state("");

    function onemailchange(email){
        signInEmail = email;
        logout();
    }
</script>

<style>
  .logo {
    height: 6em;
    padding: 1.5em;
    will-change: filter;
    transition: filter 300ms;
  }
  .logo:hover {
    filter: drop-shadow(0 0 2em #646cffaa);
  }
  .logo.svelte:hover {
    filter: drop-shadow(0 0 2em #ff3e00aa);
  }
  .read-the-docs {
    color: #888;
  }
</style>

<Router>
{#if !user.name}
{#if signInEmail}
<p role="status">Email saved. Sign in again with {signInEmail}.</p>
{/if}
<Login />
{:else}
<main>
    <h1>Hello, {user.name}</h1>
    <Route path="/projects"           component={Projects} />
    <Route                            component={Batches} />
    <Route                            component={Hello} />
    <Route>
        <Profile {onemailchange} />
    </Route>

    <a href="https://github.com/VirusRevolution/TheGatherer">GitHub repository</a>
</main>
{/if}
</Router>

