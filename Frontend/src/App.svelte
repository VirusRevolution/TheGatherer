<script>
    import { Router, Route } from 'svelte-tiny-router';
    import { user } from './lib/user.svelte';
    import Hello from './routes/Hello.svelte';
    import Login from './routes/Login.svelte';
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

{#if !user.name}
<Login />
{:else}
<main>
    <h1>Welcome, {user.name}</h1>
    <Hello/>
    <Router>
        <Route path="/login" component={Login} />
    </Router>
    <a href="https://github.com/VirusRevolution/TheGatherer">GitHub repository</a>
</main>
{/if}