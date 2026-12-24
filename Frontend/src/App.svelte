<script>
    import { Router, Route } from 'svelte-tiny-router';
    import { user, logout }  from './lib/user.svelte';

    import Batches  from './routes/Batches.svelte';
    import Hello    from './components/Hello.svelte';
    import Footer   from './components/Footer.svelte';
    import Login    from './components/Login.svelte';
    import NavBar   from './components/NavBar.svelte';
    import People   from './routes/People.svelte';
    import Profile  from './routes/Profile.svelte';
    import Projects from './routes/Projects.svelte';
</script>

<Router>
{#if !user.name}
<Login />
{:else}
    <NavBar />
    <main>
        <Route path="/"         component={Batches} />
        <Route path="/batches"  component={Batches} />
        <Route path="/people"   component={People} />
        <Route path="/profile"  component={Profile} />
        <Route path="/projects" component={Projects} />
        <Route                  component={Hello} />

    </main>
    <Footer />
{/if}
</Router>

<style>
    main {
        min-width: 0;
    }
</style>
